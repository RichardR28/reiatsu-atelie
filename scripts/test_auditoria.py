import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import comparar
from extrair import collect, ROOT


class Audit(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = json.loads((ROOT / "app/items.json").read_bytes())
            data["items"].reverse()
            data["items"][0]["name"] += " TEST"
            (folder / "items.json").write_text(json.dumps(data), encoding="utf8")
            files, ignored = collect(folder)
            self.assertFalse(ignored)
            (folder / "jogo.json").write_text(json.dumps(dict(
                dados=files, confere=True, origem=tmp, versao="teste")), encoding="utf8")
            with patch.object(comparar, "OUT", folder):
                comparar.compare(None)
            guides = json.loads((folder / "comparacao.json").read_bytes())["guias"]
            changes = guides["items.json"]["diferencas"]
            self.assertEqual(len(changes), 1)
            self.assertTrue(changes[0]["depois"].endswith(" TEST"))
            self.assertNotIn("diferencas", guides["lvl.json"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            comparar.indexed([["a"], ["a"]], 0)


if __name__ == "__main__":
    unittest.main()
