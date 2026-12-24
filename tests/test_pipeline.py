import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "scripts"))

from comum import ler_falas, tempos_proporcionais, tempo_cena  # noqa: E402
from exercicio_nota import resultado  # noqa: E402
from erro_ordem import resultado_errado  # noqa: E402
from gerar_legendas import gerar_srt, quebrar, sem_nomes, fmt  # noqa: E402
import gerar_cenas  # noqa: E402
import renderizar  # noqa: E402
import validar  # noqa: E402


class TestExercicioEErro(unittest.TestCase):
    def test_valores_do_episodio(self):
        self.assertEqual([resultado(n) for n in (9, 6, 3, 7)],
                         ["aprovado", "recuperação", "reprovado", "aprovado"])
        self.assertEqual(resultado(5), "recuperação")
        self.assertEqual(resultado(4.9), "reprovado")

    def test_erro_ordem_rouba_aprovado(self):
        self.assertEqual(resultado_errado(9), "recuperação")
        self.assertEqual(resultado_errado(6), "recuperação")
        self.assertEqual(resultado_errado(3), "reprovado")

    def test_cli_exercicio_e_erro(self):
        for arq, esperado in (("exercicio_nota.py", "nota 9 -> aprovado"),
                              ("erro_ordem.py", "nota 9 -> recuperação")):
            r = subprocess.run([sys.executable, os.path.join(BASE, arq), "9"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            self.assertIn(esperado, r.stdout)


class TestTemposLegendas(unittest.TestCase):
    def test_proporcional_e_cena(self):
        tempos = tempos_proporcionais(["a" * 10, "b" * 30], 100.0)
        self.assertEqual(tempos, [(0.0, 25.0), (25.0, 100.0)])
        self.assertEqual(tempo_cena({"linhas": [1, 2]}, tempos), (0.0, 100.0))

    def test_ler_falas_sem_nomes(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt",
                                         delete=False) as f:
            f.write("Alguem: primeira fala.\n\nsegunda sem prefixo\n")
            caminho = f.name
        self.assertEqual(ler_falas(caminho),
                         ["primeira fala.", "segunda sem prefixo"])

    def test_srt_sem_nomes_monotono(self):
        srt = gerar_srt(["Bom dia, Tamakoshi. Primeira fala aqui.",
                         "Segunda fala, Marina, um pouco mais longa."],
                        60.0)
        self.assertIn("00:00:00,000 -->", srt)
        self.assertNotIn("Tamakoshi", srt)
        self.assertNotIn("Marina", srt)
        self.assertEqual(fmt(3661.5), "01:01:01,500")
        self.assertEqual(sem_nomes("Oi, Marina."), "Oi.")

    def test_quebrar_limite(self):
        self.assertTrue(all(len(c) <= 80
                            for c in quebrar("palavra " * 40)))
        self.assertTrue(all(len(c) <= 80
                            for c in quebrar("x" * 200)))


class TestCenasV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(BASE, "cenas.json"), encoding="utf-8") as f:
            cls.cfg = json.load(f)

    def test_canal_e_cobertura_roteiro(self):
        self.assertEqual(self.cfg["titulo_canal"],
                         "Byte a Byte • Programação + IA")
        cenas = self.cfg["cenas"]
        self.assertEqual(len(cenas), 12)
        for a, b in zip(cenas, cenas[1:]):
            self.assertEqual(b["linhas"][0], a["linhas"][1] + 1)
        self.assertEqual(cenas[-1]["linhas"][1], 69)

    def test_frames_1080p_progressivos_todos_layouts(self):
        for cena in self.cfg["cenas"]:
            if cena["layout"] == "terminal":
                continue
            img1 = gerar_cenas.desenhar_cena(self.cfg, cena, 1)
            imgf = gerar_cenas.desenhar_cena(
                self.cfg, cena, len(cena["caixas"]))
            self.assertEqual(img1.size, (1920, 1080))
            self.assertNotEqual(img1.tobytes(), imgf.tobytes())

    def test_terminal_erro_correcao_1080p(self):
        linhas = renderizar.linhas_terminal(BASE)
        texto = "\n".join(linhas)
        self.assertIn("ERRO", texto)
        self.assertIn("nota 9 -> recuperação", texto)
        self.assertIn("CORREÇÃO", texto)
        self.assertIn("nota 9 -> aprovado", texto)
        cena = self.cfg["cenas"][10]
        img = gerar_cenas.desenhar_terminal(self.cfg, cena, linhas,
                                            len(linhas))
        self.assertEqual(img.size, (1920, 1080))

    def test_svg_fonte_1080p_e_capa_720p(self):
        cena = self.cfg["cenas"][4]
        svg = gerar_cenas.svg_cena(self.cfg, cena, 2)
        self.assertIn('width="1920" height="1080"', svg)
        self.assertIn("Byte a Byte", svg)
        svg_t = gerar_cenas.svg_cena(self.cfg, self.cfg["cenas"][10], 2,
                                     ["$ python3 erro_ordem.py 9", "x < y"])
        self.assertIn("x &lt; y", svg_t)
        self.assertEqual(gerar_cenas.desenhar_capa(self.cfg).size,
                         (1280, 720))

    def test_gerar_frames_e_svgs(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifesto = gerar_cenas.gerar(
                self.cfg, renderizar.linhas_terminal(BASE), tmp)
            total = sum(len(v) for v in manifesto.values())
            pngs = [a for a in os.listdir(tmp) if a.endswith(".png")]
            svgs = [a for a in os.listdir(tmp) if a.endswith(".svg")]
            self.assertEqual(len(pngs), total)
            self.assertEqual(len(svgs), total)


class TestRenderValidar(unittest.TestCase):
    def test_lista_concat_soma_duracao(self):
        cfg = json.load(open(os.path.join(BASE, "cenas.json")))
        tempos = tempos_proporcionais(["x" * 100] * 69, 924.12)
        manifesto = {c["id"]: [f"{c['id']}-01.png", f"{c['id']}-02.png"]
                     for c in cfg["cenas"]}
        with tempfile.TemporaryDirectory() as tmp:
            destino = os.path.join(tmp, "concat.txt")
            total = renderizar.lista_concat(cfg, manifesto, tempos,
                                            tmp, destino)
            self.assertAlmostEqual(total, 924.12, delta=1.0)
            self.assertIn("duration", open(destino).read())

    def test_validar_srt_e_sha(self):
        with tempfile.TemporaryDirectory() as tmp:
            srt = os.path.join(tmp, "a.srt")
            open(srt, "w").write(gerar_srt(["Uma fala.", "Outra fala."], 10))
            r = validar.validar_srt(srt, 10)
            self.assertTrue(r["monotono"] and r["dentro_da_duracao"])
            self.assertEqual(len(validar.sha256(srt)), 64)
            code, out, _ = validar.rodar([sys.executable, "-c", "print(1)"])
            self.assertEqual((code, out.strip()), (0, "1"))

    def test_ffprobe_e_loudness_video_curto(self):
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = os.path.join(tmp, "t.mp4")
            subprocess.run(
                ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                 "-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=1:r=10",
                 "-f", "lavfi", "-i", "sine=frequency=440:d=1",
                 "-c:v", "libx264", "-c:a", "aac", "-shortest", mp4],
                check=True)
            probe = validar.ffprobe(mp4)
            self.assertEqual(probe["resolucao"], "1920x1080")
            self.assertIn("integrado_lufs", validar.loudness(mp4))
            self.assertAlmostEqual(renderizar.duracao_audio(mp4), 1.0,
                                   delta=0.2)


if __name__ == "__main__":
    unittest.main()
