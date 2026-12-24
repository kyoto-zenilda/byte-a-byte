import json, unittest
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
    def test_etapa8(self):
        d = json.loads((BASE/"etapa8.json").read_text())
        s = json.loads((BASE/"etapa-08.done.json").read_text())
        self.assertEqual(d["status"], "done"); self.assertEqual(s["status"], "done")
        self.assertEqual(d["cues"], 228); self.assertTrue(all(d["checks"].values()))
        self.assertEqual(d["gaps"], []); self.assertEqual(d["sobreposicoes"], [])
        self.assertEqual(len(d["offset_acumulado_vs_manifesto"]), 12)
        self.assertTrue(all(abs(o["delta_s"]) <= 0.001 for o in d["offset_acumulado_vs_manifesto"]))
        self.assertEqual(d["nomes_pessoais"]["total"], len(d["nomes_pessoais"]["ocorrencias"]))
        self.assertEqual(s["exit"], 0)
if __name__ == "__main__":
    unittest.main()
