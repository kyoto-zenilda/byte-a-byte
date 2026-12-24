import json,subprocess,sys,unittest
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
class T(unittest.TestCase):
    def test_roteiro(self):
        d=json.loads((BASE/"roteiro.json").read_text(encoding="utf-8")); cs=d["cenas"]
        self.assertEqual(len(cs),12); self.assertEqual(cs[0]["inicio"],0)
        self.assertAlmostEqual(cs[-1]["fim"],924.120,places=3)
        self.assertAlmostEqual(sum(c["duracao"] for c in cs),924.120,places=2)
        for a,b in zip(cs,cs[1:]): self.assertEqual(a["fim"],b["inicio"])
        r=subprocess.run([sys.executable,str(BASE/"scripts/validar_roteiro.py"),str(BASE/"roteiro.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout)
if __name__=="__main__": unittest.main()
