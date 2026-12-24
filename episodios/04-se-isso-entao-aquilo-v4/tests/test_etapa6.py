import json, unittest
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
    def test_etapa6_deg1(self):
        d = json.loads((BASE/"etapa6.json").read_text()); s = json.loads((BASE/"etapa-06.done.json").read_text())
        self.assertEqual(d["status"], "done"); self.assertEqual(d["takes_ok"], 9)
        self.assertTrue(all(t["ok"] and t["prompt_sanitizado"] and t["sem_home"] and t["correcao_ok"] for t in d["takes"]))
        self.assertEqual(s["status"], "done"); self.assertEqual(s["exit"], 0)
        self.assertEqual(d["audio_sync"]["status"], "proximo_degrau_declarado")
if __name__ == "__main__": unittest.main()
