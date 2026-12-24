"""Cobertura dos main()/CLI dos scripts em diretórios temporários."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "scripts"))

import exercicio_nota  # noqa: E402
import erro_ordem  # noqa: E402
import gerar_cenas  # noqa: E402
import gerar_legendas  # noqa: E402
import renderizar  # noqa: E402
import validar  # noqa: E402


def _audio_curto(destino, segundos=2):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i",
                    f"sine=frequency=440:d={segundos}",
                    "-c:a", "libmp3lame", destino], check=True)


def _base_tmp(tmp):
    for nome in ("cenas.json", "exercicio_nota.py", "erro_ordem.py",
                 "README.md"):
        shutil.copy(os.path.join(BASE, nome), os.path.join(tmp, nome))
    roteiro = os.path.join(tmp, "roteiro.txt")
    with open(roteiro, "w", encoding="utf-8") as f:
        for i in range(69):
            f.write(f"Voz: fala numero {i} do episodio de teste.\n")
    audio = os.path.join(tmp, "audio.mp3")
    _audio_curto(audio)
    return roteiro, audio


class TestMains(unittest.TestCase):
    def test_main_exercicio_erro(self):
        self.assertEqual(exercicio_nota.main(["9", "7.5"]), 0)
        self.assertEqual(exercicio_nota.main([]), 0)
        self.assertEqual(erro_ordem.main(["9"]), 0)
        self.assertEqual(erro_ordem.main([]), 0)

    def test_main_legendas_e_cenas(self):
        with tempfile.TemporaryDirectory() as tmp:
            roteiro, _ = _base_tmp(tmp)
            srt = os.path.join(tmp, "x.srt")
            argv = ["gerar_legendas.py", "--roteiro", roteiro,
                    "--duracao", "120", "--saida", srt]
            with mock.patch.object(sys, "argv", argv):
                gerar_legendas.main()
            self.assertIn("-->", open(srt).read())
            terminal = os.path.join(tmp, "terminal.txt")
            open(terminal, "w").write("$ python3 erro_ordem.py 9\n"
                                      "nota 9 -> recuperação\n")
            argv = ["gerar_cenas.py", "--cenas",
                    os.path.join(tmp, "cenas.json"), "--saida",
                    os.path.join(tmp, "frames"), "--terminal", terminal,
                    "--capa", os.path.join(tmp, "capa.png")]
            with mock.patch.object(sys, "argv", argv):
                gerar_cenas.main()
            self.assertTrue(os.path.exists(os.path.join(tmp, "capa.png")))

    def test_renderizar_rodar_e_loudnorm(self):
        r = renderizar.rodar([sys.executable, "-c", "print('oi')"])
        self.assertEqual(r.stdout.strip(), "oi")
        with self.assertRaises(SystemExit):
            renderizar.rodar([sys.executable, "-c",
                              "import sys; sys.exit(3)"])
        with tempfile.TemporaryDirectory() as tmp:
            audio = os.path.join(tmp, "a.mp3")
            _audio_curto(audio)
            medido = renderizar.medir_loudnorm(audio)
            self.assertIn("input_i", medido)

    def test_main_renderizar_curto(self):
        with tempfile.TemporaryDirectory() as tmp:
            roteiro, audio = _base_tmp(tmp)
            argv = ["renderizar.py", "--audio", audio, "--roteiro",
                    roteiro, "--base", tmp, "--preset", "ultrafast"]
            with mock.patch.object(sys, "argv", argv):
                renderizar.main()
            self.assertTrue(os.path.exists(os.path.join(tmp, "ep4-v3.mp4")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "ep4-v3.srt")))
            self.assertIn("ERRO", open(os.path.join(
                tmp, "terminal.txt")).read())

    def test_main_validar_pacote_curto(self):
        with tempfile.TemporaryDirectory() as tmp:
            roteiro, audio = _base_tmp(tmp)
            argv = ["renderizar.py", "--audio", audio, "--roteiro",
                    roteiro, "--base", tmp, "--preset", "ultrafast"]
            with mock.patch.object(sys, "argv", argv):
                renderizar.main()
            os.makedirs(os.path.join(tmp, "scripts"))
            for nome in os.listdir(os.path.join(BASE, "scripts")):
                if nome.endswith(".py"):
                    shutil.copy(os.path.join(BASE, "scripts", nome),
                                os.path.join(tmp, "scripts", nome))
            open(os.path.join(tmp,"terminal.cast"),"w").write("{}")
            open(os.path.join(tmp,"terminal.gif"),"wb").write(b"GIF89a")
            argv = ["validar.py", "--base", tmp, "--tempo-producao-s",
                    "60", "--preset", "ultrafast", "--cobertura-pct",
                    "95", "--testes", "teste"]
            with mock.patch.object(sys, "argv", argv):
                codigo = validar.main()
            manifesto = json.load(open(os.path.join(tmp, "manifesto.json")))
            self.assertEqual(manifesto["canal"], "Byte a Byte")
            self.assertIn("tokens_retrabalho", manifesto["tokens"])
            # vídeo curto de teste: loudness/resolução ok, código 0 ou 1
            # conforme loudness do seno; manifesto sempre gerado
            self.assertIn(codigo, (0, 1))


if __name__ == "__main__":
    unittest.main()
