"""Inventário local do launcher e coleta de JSON legíveis, sem alterar o jogo."""
import argparse
import base64
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist-html" / "auditoria"


def inventory(root):
    game = root / "game"
    state = json.loads((game / ".patch/state.json").read_bytes())
    release = json.loads((root / "release.json").read_bytes())
    manifest = json.loads(base64.b64decode(release["payload"]))["game"]
    files = {}
    for entry in manifest["files"]:
        name = entry["path"]
        path = (game / name).resolve()
        if not path.is_relative_to(game.resolve()):
            raise ValueError(name)
        if not path.is_file():
            files[name] = {"confere": False, "erro": "ausente"}
            continue
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            info = {"size": path.stat().st_size, "sha256": digest}
            local = state["files"].get(name, {})
            info["confere"] = all(entry[k] == local.get(k) == v for k, v in info.items())
            if path.suffix.lower() == ".pck":
                stream.seek(0)
                magic, fmt, major, minor, patch, flags, _, offset = struct.unpack(
                    "<4s5I2Q", stream.read(40))
                if magic == b"GDPC" and fmt == 3:
                    stream.seek(offset)
                    info.update(godot=f"{major}.{minor}.{patch}", formato=fmt,
                                indice_criptografado=bool(flags & 1),
                                entradas=struct.unpack("<I", stream.read(4))[0])
        files[name] = info
    return {"versao": state["version"], "manifesto": manifest["version"],
            "arquivos": files, "confere": state["version"] == manifest["version"]
            and all(x["confere"] for x in files.values())}


def collect(folder):
    data, ignored = {}, []
    for path in sorted(folder.rglob("*.json")):
        if ".patch" in path.parts:
            continue
        if not (ROOT / "app" / path.name).is_file():
            ignored.append(str(path.relative_to(folder)))
            continue
        if path.name in data:
            raise ValueError(f"Nome duplicado: {path.name}")
        data[path.name] = json.loads(path.read_bytes())
    return data, ignored


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=ROOT.parent)
    parser.add_argument("--exportacao", type=Path)
    args = parser.parse_args()
    source = args.exportacao or args.raiz / "game"
    if not source.is_dir():
        parser.error("Diretório de origem inexistente")
    report = inventory(args.raiz)
    data, ignored = collect(source)
    report.update(origem=str(source.resolve()), ignorados=ignored, dados=data)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "jogo.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print(report["versao"], report["arquivos"], "JSON coletados", list(data))
    if not report["confere"]:
        raise SystemExit("Divergência entre instalação e manifesto")
