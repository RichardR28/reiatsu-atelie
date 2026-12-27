"""Lê as tabelas públicas de Reiatsu Online e cruza com os IDs locais."""
import argparse
import html
import json
import re
import urllib.request
from extrair import ROOT, OUT

BASE = "https://reiatsuonline.com/pt-br/database/"
APP = ROOT / "app"


def clean(s):
    return " ".join(html.unescape(re.sub("<[^>]*>", "", s)).split())


def rows(page, raw):
    if page == "leveling":
        return sorted({clean(x.replace("</p>", " · ").replace("</span><div", "</span> · <div").replace("</h3>", " · "))
                for x in re.findall(r'<li>(<span class="db-level">.*?)</li>', raw, re.S)})
    result = {}
    for chunk in raw.split('<li id="')[1:]:
        attrs, _, body = chunk.partition(">")
        if 'data-db-row="true"' not in attrs:
            continue
        key = attrs.split('"')[0].split("-", 1)[1]
        if page == "recipes":
            key = re.search('data-tags="([^"]*)"', attrs)[1] + "/" + key
            original = key
            i = 1
            while key in result:
                i += 1
                key = f"{original}#{i}"
        if key in result:
            raise ValueError(key)
        title = clean(re.search(r'<h[23]>(.*?)</h[23]>', body, re.S)[1])
        row = dict(nome=title, tags=re.search('data-tags="([^"]*)"', attrs)[1].split())
        if page == "recipes":
            body = body.split("</li>")[0]
            row["produtos"] = re.findall('#item-([a-z0-9_]+)', body.split("</h3>")[0])
            row["ingredientes"] = re.findall('#item-([a-z0-9_]+)', body.split("</h3>")[1].split("</p>")[0])
            row["detalhes"] = [clean(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', body)]
            row["nivel"] = clean(re.search('<span class="db-level">(.*?)</span>', body)[1])
        else:
            row["drops"] = [[clean(a), clean(b)] for a, b in re.findall(
                r'<li><span>([^<]+)</span><span class="db-odds [^"]+">([^<]+)</span>', body)]
        result[key] = row
    return result


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", action="store_true")
    parser.add_argument("--gerar", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    db = {}
    for page in ("drops", "relics", "recipes", "leveling"):
        path = OUT / (page + ".html")
        if not args.cache:
            with urllib.request.urlopen(BASE + page, timeout=40) as response:
                path.write_bytes(response.read())
        raw = path.read_text("utf8").split("</main>")[0]
        table = rows(page, raw)
        if not table or (page != "leveling" and len(table) != raw.count('data-db-row="true"')):
            raise ValueError("Tabela incompleta: " + page)
        if page in ("drops", "relics") and sum(len(v["drops"]) for v in table.values()) != raw.count('class="db-odds '):
            raise ValueError("Chances incompletas: " + page)
        db[page] = table
        print(page, len(table))
    save(OUT / "oficial.json", db)
    items = {x["id"]: x for x in json.loads((APP/"items.json").read_bytes())["items"]}
    relics = {x[0]: x for x in json.loads((APP/"relics_app.json").read_bytes())["r"]}
    report = {"fonte": BASE}
    for page, local in (("drops", items), ("relics", relics)):
        table = db[page]
        common = local.keys() & table.keys()
        names = {}
        tags = {}
        for key in sorted(common):
            x = local[key]
            name, tier = (x["name"], x.get("tier")) if page == "drops" else (x[1], x[3])
            if name != table[key]["nome"]:
                names[key] = [name, table[key]["nome"]]
            if tier is not None and any(t.startswith("tier-") for t in table[key]["tags"]) and f"tier-{tier}" not in table[key]["tags"]:
                tags[key] = [tier, table[key]["tags"]]
        report[page] = dict(comuns=len(common), somente_local=sorted(local.keys()-common),
                            somente_site=sorted(table.keys()-common), nomes=names, tiers=tags)
        print(page, len(common), "nomes", len(names), "tiers", len(tags))
    crafts = {h["r"]["id"]: h["r"] for item in items.values()
              for h in item["how"] if h["t"] == "craft" and h["r"].get("id")}
    checked, changes = [], {}
    for key, row in db["recipes"].items():
        rid = key.split("/", 1)[1].split("#")[0]
        xp = re.search(r"([\d.]+) XP", " ".join(row["detalhes"]))
        level = re.search(r"\d+", row["nivel"])
        if rid in crafts and xp and level:
            local = crafts[rid]
            pair = [int(level[0]), int(xp[1].replace(".", ""))]
            checked.append(key)
            if pair != [local["lvl"], local["xp"]]:
                changes[key] = dict(local=[local["lvl"], local["xp"]], site=pair)
    report["receitas"] = dict(comparadas=len(checked), divergencias_nivel_xp=changes)
    maps = json.loads((APP/"lvl.json").read_bytes())["mapnames"]
    report["areas_por_nome"] = {k: v for k, v in maps.items()
        if any(re.match(r"^Nv [\d–-]+ · " + re.escape(v) + r" · Inimigos:", x)
               for x in db["leveling"])}
    print("Receitas", len(checked), "divergências", len(changes), "áreas", len(report["areas_por_nome"]))
    sources = {k: v["drops"] for k, v in db["drops"].items()
               if k in items and v["nome"] == items[k]["name"] and v["drops"]}
    print("Itens com locais", len(sources))
    gear = {k: v["drops"] for k, v in db["relics"].items()
            if k in relics and v["nome"] == relics[k][1] and v["drops"]}
    print("Relíquias com locais", len(gear))
    sources = {"itens": sources, "reliquias": gear}
    save(OUT / "cruzamento.json", report)
    if args.gerar:
        if not all(sources.values()):
            raise ValueError("Sem locais")
        save(APP / "drops_oficiais.json", sources)


if __name__ == "__main__":
    main()
