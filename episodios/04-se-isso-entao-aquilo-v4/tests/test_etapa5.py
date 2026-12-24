import json,unittest
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
 def test_etapa5_done(self):
  d=json.loads((BASE/"etapa5.json").read_text()); s=json.loads((BASE/"etapa-05.done.json").read_text())
  self.assertEqual(d["status"],"done"); self.assertEqual(len(d["takes"]),9)
  self.assertTrue(all(t["ok"] and t["codigo_antes_execucao"] and t["sem_home"] for t in d["takes"]))
  self.assertEqual(s["status"],"done"); self.assertEqual(s["exit"],0)
 def test_frame_prova(self):
  d=json.loads((BASE/"etapa5.json").read_text())
  self.assertEqual(d["frame_prova_deg1"]["dimensoes"],[1920,1080])
  self.assertTrue((BASE/d["frame_prova_deg1"]["path"]).exists())
if __name__=="__main__": unittest.main()
