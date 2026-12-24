import json, unittest
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
    def test_manifesto(self):
        m = json.loads((BASE/"manifesto_sincronia.json").read_text())
        self.assertEqual(len(m["cenas"]), 12)
        self.assertLessEqual(m["delta_max_planejado_s"], 0.05)
        for c in m["cenas"]:
            self.assertLessEqual(c["delta_planejado_s"], 0.05)
            self.assertEqual(sum(s["frames"] for s in c["segmentos"]), c["video_frames_planejados"])
    def test_etapa7(self):
        d = json.loads((BASE/"etapa7.json").read_text())
        s = json.loads((BASE/"etapa-07.done.json").read_text())
        self.assertEqual(d["status"], "done"); self.assertEqual(s["status"], "done")
        self.assertLessEqual(d["delta_max_real_clipes_s"], 0.05)
        self.assertEqual((d["video"]["largura"], d["video"]["altura"]), (1920, 1080))
        self.assertAlmostEqual(d["loudness_final_lufs"], -14, delta=1.0)
        self.assertEqual(d["legendas"]["cues"], 228)
if __name__ == "__main__": unittest.main()
