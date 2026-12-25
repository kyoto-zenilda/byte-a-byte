import json, subprocess, sys, unittest
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from render_svg import validar, montar, PALETA

class TestMotor(unittest.TestCase):
    def test_paleta_template(self):
        dados = json.loads((RAIZ / "diagramas.json").read_text())["cena_01"]
        svg = montar(dados)
        self.assertEqual(validar(svg), [])
        for cor in PALETA: self.assertIn(cor, svg)
    def test_trava_cor_ausente(self):
        self.assertTrue(validar('<svg viewBox="0 0 1920 1080"></svg>'))
    def test_trava_area_segura(self):
        svg = montar(json.loads((RAIZ / "diagramas.json").read_text())["cena_01"])
        self.assertTrue(validar(svg.replace('x="120"', 'x="10"', 1)))
    def test_sync(self):
        p = json.loads((RAIZ / "prova_sync.json").read_text())
        for c in ("cena_01", "cena_02"):
            self.assertLessEqual(p[c]["diferenca_s"], 0.05)
    def test_terminal_codigo_antes_execucao(self):
        cast = (RAIZ / "cenas/terminal.cast").read_text()
        driver = (RAIZ / "scripts/terminal_driver.py").read_text()
        self.assertLess(driver.index("nl -ba erro.py"), driver.index("python3 erro.py"))
        self.assertLess(driver.index("diff -u"), driver.index("python3 correto.py"))
        self.assertIn("def resultado", cast)  # código-fonte visível no cast
        self.assertNotIn("/home/", cast)
    def test_erro_e_correto(self):
        e = subprocess.check_output([sys.executable, str(RAIZ / "erro.py"), "9"], text=True)
        c = subprocess.check_output([sys.executable, str(RAIZ / "correto.py"), "9"], text=True)
        self.assertIn("recuperação", e); self.assertIn("aprovado", c)
    def test_sem_pillow(self):
        for s in (RAIZ / "scripts").glob("*.py"):
            self.assertNotIn("PIL", s.read_text(), s.name)

if __name__ == "__main__":
    unittest.main()

class TestFase1(unittest.TestCase):
    def test_schema_max_chars(self):
        from render_svg import validar_schema
        d = json.loads((RAIZ/"diagramas.json").read_text())["cena_01"]
        self.assertEqual(validar_schema(d), [])
        d2 = json.loads(json.dumps(d)); d2["cards"][0]["titulo"] = "x"*29
        self.assertTrue(validar_schema(d2))
    def test_largura_real_estouro(self):
        from render_svg import validar_larguras
        d = json.loads((RAIZ/"diagramas.json").read_text())["cena_01"]
        erros, medidas = validar_larguras(d)
        self.assertEqual(erros, []); self.assertIn("cards[0].titulo", medidas)
        d["cards"][0]["texto"] = "W"*34
        erros, _ = validar_larguras(d); self.assertTrue(erros)
    def test_srt_offset_acumulado(self):
        from build_audio import srt_offset_acumulado, parse_srt
        srt = srt_offset_acumulado([(10.0, [(0.0, 2.0, "a")]), (5.0, [(0.5, 1.5, "b")])])
        cues = parse_srt(srt)
        self.assertEqual(cues[1][0], 10.5)
    def test_loudnorm_so_final(self):
        m = (RAIZ/"scripts/montar_video.py").read_text()
        self.assertEqual(m.count("\"-af\", \"loudnorm=I=-14"), 1)
        self.assertNotIn("loudnorm", (RAIZ/"scripts/build_audio.py").read_text().split("Sem loudnorm")[0][-200:])
    def test_env_status(self):
        e = json.loads((RAIZ/"env_status.json").read_text())
        self.assertEqual(e["ps1"], "aluno@byteabyte:~$ ")
        self.assertTrue(e["fonte_efetiva_svg"]["arquivo"])
        for b in ("agg", "ffmpeg", "ffprobe"):
            self.assertTrue(e["ferramentas"][b]["sha256"], b)
        self.assertIn("rsvg-convert", e["ferramentas"])
    def test_cache_registrado(self):
        c = json.loads((RAIZ/"cenas/cache.json").read_text())
        self.assertEqual(set(c), {"cena_01", "cena_02"})
