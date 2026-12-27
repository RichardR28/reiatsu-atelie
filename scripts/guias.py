"""Organiza receitas, coleta e áreas sem modificar os cadastros originais."""
import json
import re
from collections import Counter
from oficial import APP, OUT, save

PROF = dict(fishing="Pesca", cooking="Culinária", firemaking="Fogo",
            smithing="Ferraria", herblore="Herbalismo", crafting="Artesanato")


def parts(text, ids):
    result = []
    for part, ident in zip(text.split(", "), ids, strict=True):
        count, name = re.fullmatch(r"(?:(\d+)× )?(.+)", part).groups()
        result.append([ident, name, int(count or 1)])
    return result


def generate():
    db = json.loads((OUT / "oficial.json").read_bytes())
    items = {r["id"]: r for r in json.loads((APP/"items.json").read_bytes())["items"]}
    relics = {r[0]: r for r in json.loads((APP/"relics_app.json").read_bytes())["r"]}
    missing = sorted(items.keys() - db["drops"].keys())
    extra = db["drops"].keys() - items.keys()
    report = dict(itens_locais={k: [items[k]["name"], items[k]["cat"]] for k in missing},
                  categorias=dict(Counter(items[k]["cat"] for k in missing)),
                  drops_que_sao_reliquias=sorted(extra & relics.keys()),
                  exclusivos_site=sorted(extra - relics.keys()),
                  reliquias_locais={k: relics[k][1] for k in sorted(relics.keys()-db["relics"].keys())},
                  repetidas=[])
    records, seen, areas = [], {}, []
    for key, row in db["recipes"].items():
        base = key.split("#")[0]
        if seen.get(base) == row:
            report["repetidas"].append(key)
            continue
        seen[base] = row
        prof = PROF[key.split("/")[0].removeprefix("prof-")]
        detail = " · ".join(row["detalhes"])
        xp = int(re.search(r"([\d.]+) XP$", detail)[1].replace(".", ""))
        inputs = parts(row["detalhes"][0].removeprefix("Ingredientes: "), row["ingredientes"])
        outputs = parts(row["nome"], row["produtos"])
        for ident, name, qty in inputs:
            if items[ident]["name"] != name or qty <= 0:
                raise ValueError((key, ident, name))
        records.append([prof, int(row["nivel"].split()[-1]), xp, row["nome"], detail, "Receita", inputs, outputs])
    for item in items.values():
        for h in item["how"]:
            if h["t"] == "gather":
                records.append([h["prof"], h["lvl"], h.get("xp"), item["name"],
                                "Nó de cristal" if h.get("crystal") else "Coleta", "Coleta"])
    for line in db["leveling"]:
        level, rest = line.split(" · ", 1)
        lo, hi = map(int, level.removeprefix("Nv ").split("–"))
        place, enemies = rest.split(" · Inimigos:", 1)
        areas.append([lo, hi, place, enemies.strip()])
    save(OUT/"exclusivos.json", report)
    save(APP/"guias.json", dict(profissoes=records, areas=sorted(areas)))
    print(Counter(r[5] for r in records), len(areas), len(report["exclusivos_site"]))


if __name__ == "__main__":
    generate()
