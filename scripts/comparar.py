"""Compara o Ateliê com a coleta ou com uma revisão anterior do próprio Ateliê."""
import argparse
import json
import re
import subprocess
from extrair import ROOT, OUT


def indexed(rows, key):
    result = {}
    for row in rows:
        ident = row[key]
        if ident in result:
            raise ValueError(f"ID repetido: {ident}")
        result[ident] = row
    return result


def normalize(name, obj):
    if not isinstance(obj, dict):
        raise ValueError(f"Formato incompatível em {name}")
    obj = obj.copy()
    if name == "items.json":
        obj["items"] = indexed(obj["items"], "id")
    if name == "relics_app.json":
        obj["r"] = indexed(obj["r"], 0)
    return obj


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(a.keys() | b.keys()):
            p = path + "/" + key.replace("~", "~0").replace("/", "~1")
            if key not in a:
                yield {"campo": p, "tipo": "novo", "depois": b[key]}
            elif key not in b:
                yield {"campo": p, "tipo": "removido", "antes": a[key]}
            else:
                yield from diff(a[key], b[key], p)
    elif a != b or isinstance(a, bool) != isinstance(b, bool):
        yield {"campo": path, "tipo": "alterado", "antes": a, "depois": b}


def compare(rev):
    app = {p.name: json.loads(p.read_bytes()) for p in sorted((ROOT / "app").glob("*.json"))}
    lvl = app["lvl.json"]
    missing = {key: sorted(set(spot["mobs"]) - lvl["mobs"].keys())
               for key, spot in lvl["spots"].items()}
    report = {"monstros_sem_cadastro": {k: v for k, v in missing.items() if v},
              "guias": {}}
    if rev:
        commit = subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options",
                                          rev + "^{commit}"], cwd=ROOT, text=True).strip()
        report["sentido"] = commit + " -> Ateliê local"
        names = subprocess.check_output(["git", "ls-tree", "--name-only", commit + ":app"],
                                        cwd=ROOT, text=True).splitlines()
        source = {n: json.loads(subprocess.check_output(["git", "show", commit + ":app/" + n],
                                                       cwd=ROOT)) for n in names if n.endswith(".json")}
    else:
        game = json.loads((OUT / "jogo.json").read_bytes())
        if not game["confere"]:
            raise SystemExit("Confira a instalação antes de comparar")
        source = game["dados"]
        version = re.search(r'\d+\.\d+\.\d+', app["news.json"]["ver"])
        report.update(sentido="Ateliê local -> fonte", origem=game["origem"],
                      jogo=game["versao"], guia=version.group() if version else None)
    for name in sorted(app.keys() | source.keys()):
        current = normalize(name, app[name]) if name in app else None
        row = {"secoes": {k: len(v) for k, v in (current or {}).items()
                          if isinstance(v, (dict, list))}}
        if name not in source and not rev:
            row["estado"] = "sem fonte comparável"
        else:
            other = normalize(name, source[name]) if name in source else None
            changes = list(diff(other, current) if rev else diff(current, other))
            row.update(estado="divergente" if changes else "igual", diferencas=changes)
        report["guias"][name] = row
        print(name, row["estado"], len(row.get("diferencas", [])) if "diferencas" in row else "")
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / ("historico.json" if rev else "comparacao.json")
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print("Locais com referências ausentes:", len(report["monstros_sem_cadastro"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anterior")
    compare(parser.parse_args().anterior)
