import json, pathlib, unittest
V4 = pathlib.Path(__file__).resolve().parent.parent
class TestDiagramas(unittest.TestCase):
    def test_11_cenas_44_frames_progressivos(self):
        m = json.loads((V4/"svg_manifest.json").read_text())
        self.assertEqual(len(m["cenas_svg"]), 11)
        self.assertEqual(m["frames"], 44)
        self.assertTrue(m["paleta_validada"])
        self.assertLessEqual(m["max_caixas_encontradas"], 6)
        etapa1 = (V4/"frames/01-abertura-etapa01.svg").read_text()
        etapa4 = (V4/"frames/01-abertura-etapa04.svg").read_text()
        self.assertEqual(etapa1.count('opacity="0.35"'), 3)
        self.assertEqual(etapa4.count('opacity="0.35"'), 0)
        for cor in m["paleta"]:
            self.assertIn(cor, etapa1)
if __name__ == "__main__":
    unittest.main()
