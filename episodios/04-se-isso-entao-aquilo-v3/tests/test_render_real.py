import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
BASE = os.path.join(os.path.dirname(__file__), "..")
class TestRenderReal(unittest.TestCase):
    def test_sem_pillow_nos_frames(self):
        src = open(os.path.join(BASE,"scripts/render_real.py")).read()
        self.assertIn("cairosvg", src); self.assertIn("asciinema", src)
        self.assertIn("agg", src); self.assertNotIn("from PIL", src)
    def test_cast_real_sanitizado(self):
        cast = open(os.path.join(BASE,"terminal.cast")).read()
        self.assertIn("aluno@byteabyte", cast)
        self.assertIn("recuperação", cast); self.assertIn("aprovado", cast)
        self.assertNotIn("/home/", cast)
    def test_frames_1920(self):
        import subprocess
        for f in ("frames/01-abertura-01.png","frames/11-exercicio-19.png"):
            out = subprocess.check_output(["ffprobe","-v","error","-show_entries",
                "stream=width,height","-of","csv=p=0",os.path.join(BASE,f)]).decode()
            self.assertIn("1920,1080", out)
if __name__ == "__main__": unittest.main()
