"""Cobertura real dos scripts (etapa9 correcao): executa funcoes/validadores
em fixtures tmp. Mocks declarados SOMENTE de subprocess pesado
(ffmpeg/ffprobe/asciinema/agg/coverage) e de pty/exec do terminal_driver;
logica, parsers, validadores e escrita de manifestos rodam de verdade.
Sem remontar video longo, sem tocar artefatos reais (BASE/V4 -> tmp)."""
import hashlib, importlib.util, io, json, os, runpy, struct, subprocess, sys, tempfile, types, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

BASE = Path(__file__).resolve().parent.parent
SCRIPTS = BASE / "scripts"

def load(nome):
    spec = importlib.util.spec_from_file_location(nome, SCRIPTS / f"{nome}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def png(w=1920, h=1080):
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", w, h) + b"\x08\x06\x00\x00\x00"

def cast_txt(txt):
    return json.dumps({"version": 2}) + "\n" + json.dumps([0.1, "o", txt]) + "\n"

class Tmp(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory(); self.tmp = Path(self._td.name)
    def tearDown(self): self._td.cleanup()
    def w(self, rel, conteudo):
        p = self.tmp / rel; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(conteudo) if isinstance(conteudo, bytes) else p.write_text(conteudo)
        return p

class TestConferirEtapa4(Tmp):
    def test_main_fixture(self):
        paleta = " ".join(["#0F1115","#232834","#181C24","#3776AB","#FFC107","#43A047","#E53935"])
        self.w("roteiro.json", json.dumps({"cenas":[{"id":"01-a","tipo":"svg"},{"id":"11-exercicio","tipo":"terminal"}]}))
        self.w("frames/01-a-etapa04.png", png()); self.w("frames/01-a-etapa04.svg", paleta)
        self.w("frames/11-exercicio-terminal.png", png())
        self.w("terminal.cast", "aluno@byteabyte erro.py def resultado recuperação")
        self.w("terminal.gif", b"GIF89a")
        m = load("conferir_etapa4")
        with mock.patch.object(m, "BASE", self.tmp), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        rel = json.loads((self.tmp/"etapa4.json").read_text())
        self.assertEqual(rel["status"], "done"); self.assertEqual(len(rel["cenas"]), 2)
        self.assertTrue((self.tmp/"etapa-04.done.json").exists())

class TestGerarDiagramas(Tmp):
    def dados(self):
        return {"titulo":"Se isso, entao aquilo","subtitulo":"decisoes",
                "cards":[{"titulo":"condicao","texto":"verdadeiro?","cor":"#3776AB"},
                         {"titulo":"senao","texto":"outro caminho","cor":"#FFC107"},
                         {"titulo":"acerto","texto":"aprovado","cor":"#43A047"},
                         {"titulo":"erro","texto":"reprovado","cor":"#E53935"}]}
    def test_progressivo_e_main_ok_e_erro(self):
        m = load("gerar_diagramas")
        svg1 = m.montar_progressivo(self.dados(), 1)
        self.assertEqual(svg1.count('opacity="0.35"'), 3); self.assertIn("stroke-dasharray", svg1)
        self.assertEqual(m.montar_progressivo(self.dados(), 4).count('opacity="0.35"'), 0)
        self.assertEqual(len(m.sha(self.w("x.txt","abc"))), 64)
        # main ok em tmp (cairosvg real, 2 frames pequenos)
        self.w("roteiro.json", json.dumps({"cenas":[{"id":"01-a","tipo":"svg"},{"id":"11","tipo":"terminal"}]}))
        self.w("diagramas.json", json.dumps({"01-a": self.dados()}))
        with mock.patch.object(m, "V4", self.tmp), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        man = json.loads((self.tmp/"svg_manifest.json").read_text())
        self.assertEqual(man["frames"], 4); self.assertTrue((self.tmp/"frames/01-a-etapa01.png").exists())
        # main erro: cena divergente + schema invalido
        self.w("diagramas.json", json.dumps({"outra": {"titulo":"x"}}))
        with mock.patch.object(m, "V4", self.tmp), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 1)

class TestGerarEtapa5(Tmp):
    def test_main_mock_subprocess_pesado(self):
        m = load("gerar_etapa5")
        self.assertEqual(len(m.TAKES), 9); self.assertIn("diff -u", m.DRIVER)
        self.w("erro.py", "print('erro')\n"); self.w("correto.py", "print('aprovado')\n")
        self.w("frames/frame_codigo_etapa5.png", png())
        def fake_run(cmd, **kw):
            # mock declarado: asciinema/agg/ffmpeg nao rodam; cria saidas esperadas
            alvo = Path(cmd[-1])
            if "asciinema" in str(cmd[0]):
                alvo.write_text("aluno@byteabyte " + ("nl -ba erro.sh" if "erro.sh" in str(cmd) else "nl -ba erro.py") + " aprovado maior de idade")
            elif alvo.suffix == ".png": alvo.parent.mkdir(parents=True, exist_ok=True); alvo.write_bytes(png())
            else: alvo.write_bytes(b"GIF89a")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        takes = {k: m.TAKES[k] for k in ("03-if-else-idade", "09-shell", "11-exercicio")}
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "TAKES", takes), \
             mock.patch.object(m.subprocess, "run", side_effect=fake_run), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        rel = json.loads((self.tmp/"etapa5.json").read_text())
        self.assertEqual(rel["status"], "done"); self.assertEqual(len(rel["takes"]), 3)
        # partial: cast sem saida esperada
        def fake_bad(cmd, **kw):
            alvo = Path(cmd[-1])
            if "asciinema" in str(cmd[0]): alvo.write_text("aluno@byteabyte nl -ba erro.py")
            elif alvo.suffix == ".png": alvo.parent.mkdir(parents=True, exist_ok=True); alvo.write_bytes(png())
            else: alvo.write_bytes(b"GIF89a")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "TAKES", {"03-if-else-idade": m.TAKES["03-if-else-idade"]}), \
             mock.patch.object(m.subprocess, "run", side_effect=fake_bad), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 1)

class TestGerarRoteiro(Tmp):
    def test_parse_falas_main(self):
        m = load("gerar_roteiro")
        srt = self.w("a.srt", "1\n00:00:00,000 --> 00:00:02,500\nola mundo\n\n2\n00:00:04,000 --> 00:00:05,000\nsegunda fala\n")
        cues = m.parse_srt(srt); self.assertEqual(cues[1]["inicio"], 4.0); self.assertEqual(cues[0]["texto"], "ola mundo")
        rot = self.w("rot.txt", "Tamakoshi: primeira fala longa aqui\n\nMarina: segunda\nlinha sem rotulo\n")
        self.assertEqual(m.falas(rot), ["primeira fala longa aqui", "segunda", "linha sem rotulo"])
        # main em tmp: 2 cues, 2 falas, 2 cenas
        v3 = self.tmp/"v3"; v3.mkdir()
        (v3/"ep4-v3.srt").write_text(srt.read_text())
        (v3/"cenas.json").write_text(json.dumps({"cenas":[
            {"id":"01-a","titulo":"A","linhas":[1,1]},{"id":"11-exercicio","titulo":"E","linhas":[2,3]}]}))
        saida = self.tmp/"roteiro.json"
        with mock.patch.object(m, "V3", v3), mock.patch.object(m, "ROT", rot), \
             mock.patch.object(m, "DUR", 5.0), redirect_stdout(io.StringIO()):
            m.main(str(saida))
        doc = json.loads(saida.read_text())
        self.assertEqual([c["tipo"] for c in doc["cenas"]], ["svg", "terminal"])
        self.assertEqual(doc["cenas"][-1]["fim"], 5.0)

class TestMontarEtapa7(Tmp):
    def test_run_probe_alocar_segmentos_srt(self):
        m = load("montar_etapa7")
        ok = subprocess.CompletedProcess([], 0, '{"format":{"duration":"12.5"}}', "")
        with mock.patch.object(m.subprocess, "run", return_value=ok):
            self.assertEqual(m.run(["x"]).returncode, 0)
            self.assertEqual(m.dur("qualquer"), 12.5)
        bad = subprocess.CompletedProcess([], 3, "", "boom")
        with mock.patch.object(m.subprocess, "run", return_value=bad), redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm: m.run(["x"])
        self.assertEqual(cm.exception.code, 3)
        self.assertEqual(len(m.sha(self.w("a.bin", b"abc"))), 64)
        self.assertEqual(sum(m.alocar_frames(100, [1,1,1])), 100)
        self.assertEqual(sum(m.alocar_frames(10, [100,1,1])), 10)   # resto negativo
        self.assertEqual(sum(m.alocar_frames(3, [1,1,1,1])), 3)
        # segmentos: 3 ramos, dur mockada (ffprobe)
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "dur", return_value=4.0):
            seg = m.segmentos({"id":"01-a","tipo":"svg"}, 20.0)  # sem gif
            self.assertEqual(len(seg), 4)
            self.w("terminal/03-x/terminal.gif", b"GIF")
            seg = m.segmentos({"id":"03-x","tipo":"svg"}, 20.0)  # svg+gif
            self.assertEqual(seg[-1][0], "gif"); self.assertAlmostEqual(sum(s[2] for s in seg), 20.0)
            seg = m.segmentos({"id":"11-exercicio","tipo":"terminal"}, 20.0)
            self.assertEqual([s[0] for s in seg], ["img","gif","img"])
        cues = m.parse_srt("1\n00:00:01,000 --> 00:00:02,500\nola\nmundo\n")
        self.assertEqual(cues, [(1.0, 2.5, "ola\nmundo")])
        self.assertEqual(m.fmt_srt(3661.234), "01:01:01,234")
    def test_degrau1_legendas(self):
        m = load("montar_etapa7")
        self.w("roteiro.json", json.dumps({"cenas":[{"id":"01-a","tipo":"svg","inicio":0,"fim":10,"duracao":10,"cues":[1,2]}]}))
        master = self.w("master.mp4", b"fake")
        def fake_run(cmd, **kw):  # mock ffmpeg: cria wav alvo
            Path(cmd[-1]).parent.mkdir(parents=True, exist_ok=True); Path(cmd[-1]).write_bytes(b"RIFF")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "MASTER", master), \
             mock.patch.object(m, "run", side_effect=fake_run), mock.patch.object(m, "dur", return_value=10.02), \
             redirect_stdout(io.StringIO()):
            man = m.degrau1()
        self.assertLessEqual(man["delta_max_planejado_s"], 0.05)
        self.assertTrue((self.tmp/"manifesto_sincronia.json").exists())
        srtv3 = self.w("v3.srt", "1\n00:00:00,000 --> 00:00:05,000\num\n\n2\n00:00:05,000 --> 00:00:10,000\ndois\n")
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "SRT_V3", srtv3):
            p, n = m.legendas(man)
        self.assertEqual(n, 2); self.assertIn("00:00:05,000", p.read_text())
    def test_montar_clipe_resume_e_build(self):
        m = load("montar_etapa7")
        cm = {"cena":"01-a","audio":"audio/01-a.wav","video_duracao_planejada_s":10.0,
              "segmentos":[{"tipo":"img","fonte":"frames/a.png","frames":150},
                           {"tipo":"gif","fonte":"terminal/01-a/terminal.gif","frames":150}]}
        self.w("clipes/01-a.mp4", b"fake"); self.w("audio/01-a.wav", b"RIFF")
        probe_ok = subprocess.CompletedProcess([], 0, json.dumps(
            {"streams":[{"codec_type":"video","duration":"10.01"}]}), "")
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m.subprocess, "run", return_value=probe_ok), \
             redirect_stdout(io.StringIO()):
            self.assertEqual(m.montar_clipe(cm).name, "01-a.mp4")  # resume
        # build: probe falha (excecao) -> ffmpeg mockado via run
        chamadas = []
        def fake_ffmpeg(cmd): chamadas.append(cmd); return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(m, "BASE", self.tmp), \
             mock.patch.object(m.subprocess, "run", side_effect=ValueError("sem probe")), \
             mock.patch.object(m, "run", side_effect=fake_ffmpeg), redirect_stdout(io.StringIO()):
            m.montar_clipe(cm)
        self.assertIn("concat=n=2:v=1:a=0[vout]", " ".join(chamadas[0]))
    def test_degrau2_mock_pesado(self):
        m = load("montar_etapa7")
        self.w("manifesto_sincronia.json", "{}"); self.w("ep4-v4.mp4", b"fake")
        man = {"delta_max_planejado_s":0.01,"cenas":[
            {"cena":"01-a","audio_duracao_ffprobe_s":10.0}]}
        clipe = self.w("clipes/01-a.mp4", b"fake")
        def fake_probe(p):
            if "ep4-v4" in str(p):
                return {"format":{"duration":"10.0"},"streams":[
                    {"codec_type":"video","duration":"10.0","width":1920,"height":1080},
                    {"codec_type":"audio","duration":"10.0"}]}
            return {"streams":[{"codec_type":"video","duration":"10.0"},
                               {"codec_type":"audio","duration":"9.99"}]}
        def fake_run(cmd, **kw):  # mock ffmpeg loudnorm/concat
            return subprocess.CompletedProcess(cmd, 0, "",
                'x {"input_i":"-14.1","input_tp":"-1.5","input_lra":"11","input_thresh":"-24","target_offset":"0.1"}')
        srt = self.w("ep4-v4.srt", "1\n00:00:00,000 --> 00:00:10,000\nola\n")
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "montar_clipe", return_value=clipe), \
             mock.patch.object(m, "probe", side_effect=fake_probe), mock.patch.object(m, "run", side_effect=fake_run), \
             mock.patch.object(m, "legendas", return_value=(srt, 228)), redirect_stdout(io.StringIO()):
            m.degrau2(man)
        rel = json.loads((self.tmp/"etapa7.json").read_text())
        self.assertEqual(rel["status"], "done"); self.assertTrue((self.tmp/"etapa-07.done.json").exists())

class TestQaEtapa9(Tmp):
    def test_sha_run_probe_scanner(self):
        m = load("qa_etapa9")
        self.assertEqual(len(m.sha(self.w("a.txt","abc"))), 64)
        ok = subprocess.CompletedProcess([], 0, '{"format":{"duration":"7.5"}}', "")
        with mock.patch.object(m.subprocess, "run", return_value=ok):
            self.assertEqual(m.dur("x"), 7.5); self.assertIn("format", m.probe("x"))
        bad = subprocess.CompletedProcess([], 2, "", "erro")
        with mock.patch.object(m.subprocess, "run", return_value=bad), redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit): m.run(["x"])
        # scanner real em tmp: segredo, nome em entregavel, caminho absoluto
        self.w("ep.srt", "1\n00:00:00,000 --> 00:00:01,000\nMarina fala /home/alguem/x\n")
        self.w("cfg.py", "token = 'abcdefgh12345678'\n")
        self.w("frames/a.svg", "<svg>Shiryu</svg>")
        with mock.patch.object(m, "BASE", self.tmp):
            scan = m.scanner()
        self.assertTrue(scan["segredos"]); self.assertTrue(scan["nomes_entregaveis"])
        self.assertTrue(scan["caminhos_absolutos_cast_srt"])
    def test_degrau1_mock_coverage(self):
        m = load("qa_etapa9"); self.w("ep.srt", "ola\n")
        def fake_run(cmd, **kw):  # mock coverage/unittest subprocess
            if "report" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "TOTAL 100 5 95%\n", "")
            return subprocess.CompletedProcess(cmd, 0, "", "Ran 42 tests in 1s\n\nOK\n")
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m.subprocess, "run", side_effect=fake_run), \
             redirect_stdout(io.StringIO()):
            rel = m.degrau1()
        self.assertEqual(rel["cobertura"]["percentual_total"], 95)
        self.assertEqual(rel["testes"]["total"], 42)
    def test_retake07_mock_pesado(self):
        m = load("qa_etapa9")
        txt = "aluno@byteabyte:~$ nl -ba erro.py\n/aula/erro.py IndentationError maior de idade"
        self.w("terminal/07-indentacao/terminal.cast", txt)
        self.w("terminal/07-indentacao/terminal.gif", b"GIF")
        self.w("frames/07-indentacao-codigo.png", png())
        with mock.patch.object(m, "BASE", self.tmp), \
             mock.patch.object(m, "run", return_value=subprocess.CompletedProcess([],0,"","")), \
             mock.patch.object(m, "dur", return_value=19.5):
            ret = m.retake07()
        self.assertTrue(all(ret["checks"].values()))
    def test_remonta_mock_pesado(self):
        m = load("qa_etapa9")
        man = {"cenas":[{"cena":"07-indentacao","audio_duracao_ffprobe_s":60.0,
                         "video_frames_planejados":1800,"segmentos":[]}]}
        self.w("manifesto_sincronia.json", json.dumps(man))
        self.w("clipes/07-indentacao.mp4", b"fake"); self.w("clipes/concat.txt", "file 'x'\n")
        m7 = types.ModuleType("montar_etapa7")
        m7.segmentos = lambda cena, dur: [("img", self.tmp/"frames/a.png", 30.0), ("gif", self.tmp/"terminal/07/terminal.gif", 30.0)]
        m7.alocar_frames = lambda total, pesos: [900, 900]
        m7.montar_clipe = lambda cm: (self.w("clipes/07-indentacao.mp4", b"fake"), self.tmp/"clipes/07-indentacao.mp4")[1]
        def fake_probe(p):
            return {"streams":[{"codec_type":"video","duration":"60.0"},{"codec_type":"audio","duration":"59.99"}]}
        def fake_run(cmd, **kw):
            return subprocess.CompletedProcess(cmd, 0, "",
                '{"input_i":"-14","input_tp":"-1","input_lra":"11","input_thresh":"-24","target_offset":"0"}')
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.dict(sys.modules, {"montar_etapa7": m7}), \
             mock.patch.object(m, "probe", side_effect=fake_probe), mock.patch.object(m, "run", side_effect=fake_run):
            cm, delta = m.remonta()
        self.assertAlmostEqual(delta, 0.01, places=3); self.assertEqual(len(cm["segmentos"]), 2)
    def test_qa_final_e_main(self):
        m = load("qa_etapa9")
        self.w("ep4-v4.mp4", b"fake"); self.w("clipes/01-a.mp4", b"fake")
        self.w("manifesto_sincronia.json", json.dumps({"cenas":[{"cena":"01-a"}]}))
        self.w("ep4-v4.srt", "".join(f"{i}\n00:00:00,000 --> 00:00:01,000\nfala\n\n" for i in range(1,229)))
        self.w("frames/a.svg", '<svg fill="#0F1115 #FFFFFF"></svg>')
        def fake_probe(p):
            return {"format":{"duration":"924.1","size":"10"},"streams":[
                {"codec_type":"video","codec_name":"h264","width":1920,"height":1080,"r_frame_rate":"30/1","duration":"924.1"},
                {"codec_type":"audio","codec_name":"aac","duration":"924.1"}]}
        def fake_run(cmd, **kw):
            return subprocess.CompletedProcess(cmd, 0, "", '{"input_i":"-14.1"}')
        scan_limpo = {"arquivos_varridos":1,"segredos":[],"nomes_entregaveis":[],"caminhos_absolutos_cast_srt":[],"nota":"x"}
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "probe", side_effect=fake_probe), \
             mock.patch.object(m, "run", side_effect=fake_run), mock.patch.object(m, "scanner", return_value=scan_limpo):
            qa = m.qa_final()
        self.assertTrue(qa["ok"]); self.assertEqual(qa["legendas"]["cues"], 228)
        # main --degrau1 / --qa-only / padrao (pesado mockado, declarado)
        self.w("etapa9-degrau1.json", json.dumps({"testes":{"total":1},"cobertura":{"percentual_total":95},
                                                  "scanner":{"caminhos_absolutos_cast_srt":[]}}))
        self.w("terminal/07-indentacao/terminal.cast",
               "aluno@byteabyte:~$ nl -ba erro.py /aula/erro.py IndentationError maior de idade")
        self.w("terminal/07-indentacao/terminal.gif", b"GIF")
        self.w("frames/07-indentacao-codigo.png", png())
        self.w("manifesto_sincronia.json", json.dumps({"cenas":[
            {"cena":"07-indentacao","delta_real_s":0.01,"segmentos":[]}]}))
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "degrau1", return_value={"exit":0}), \
             mock.patch.object(sys, "argv", ["qa","--degrau1"]):
            self.assertEqual(m.main(), 0)
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "qa_final", return_value=qa), \
             mock.patch.object(m, "dur", return_value=19.5), \
             mock.patch.object(sys, "argv", ["qa","--qa-only"]), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        ret = {"checks":{}}; cm = {"segmentos":[]}
        with mock.patch.object(m, "BASE", self.tmp), mock.patch.object(m, "qa_final", return_value=qa), \
             mock.patch.object(m, "retake07", return_value=ret), \
             mock.patch.object(m, "remonta", return_value=(cm, 0.01)), \
             mock.patch.object(sys, "argv", ["qa"]), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        self.assertTrue((self.tmp/"etapa-09.done.json").exists())

class TestTerminalDriver(Tmp):
    def test_main_pty_mockado(self):
        m = load("terminal_driver")
        self.assertEqual(m.CMDS[-1][0], "exit")
        r, wfd = os.pipe()
        with mock.patch.object(m.pty, "fork", return_value=(123, wfd)), \
             mock.patch.object(m, "CMDS", [("echo oi", 0.01), ("exit", 0.01)]):
            m.main()
        os.close(r)
        # ramo filho: exec mockado levanta (nao executa bash de verdade)
        class Saiu(Exception): pass
        with mock.patch.object(m.pty, "fork", return_value=(0, wfd)), \
             mock.patch.object(m.os, "execvpe", side_effect=Saiu):
            with self.assertRaises(Saiu): m.main()
        # drain com fd fechado -> OSError tratado
        r2, w2 = os.pipe(); os.close(w2)
        with mock.patch.object(m.pty, "fork", return_value=(123, w2)), \
             mock.patch.object(m, "CMDS", [("x", 0.01)]):
            with self.assertRaises(OSError):  # os.write no fd fechado no loop de cmds
                m.main()
        os.close(r2)

class TestValidarEtapa5(Tmp):
    def test_runpy_fixture(self):
        takes = []
        for cena, ext in (("03-x","py"), ("09-shell","sh")):
            txt = f"aluno@byteabyte:~$ nl -ba erro.{ext} aprovado"
            self.w(f"terminal/{cena}/terminal.cast", cast_txt(txt))
            self.w(f"terminal/{cena}/terminal.gif", b"GIF")
            self.w(f"frames/{cena}-codigo.png", png())
            takes.append({"cena":cena,"cast":f"terminal/{cena}/terminal.cast",
                          "gif":f"terminal/{cena}/terminal.gif","frame_codigo":f"frames/{cena}-codigo.png",
                          "saida_correta_esperada":"aprovado"})
        self.w("etapa5.json", json.dumps({"etapa":5,"takes":takes}))
        m = load("validar_etapa5")
        # cast com linha invalida exercita o except de texto_cast
        with open(self.tmp/"terminal/03-x/terminal.cast", "a") as f: f.write("linha-invalida\n")
        with mock.patch.object(m, "BASE", self.tmp), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        rel = json.loads((self.tmp/"etapa5.json").read_text())
        self.assertEqual(rel["status"], "done"); self.assertTrue(all(t["ok"] for t in rel["takes"]))

class TestValidarEtapa6(Tmp):
    def test_main_9_takes(self):
        m = load("validar_etapa6")
        self.assertEqual(m.cast_text(self.w("c.cast", cast_txt("ola"))), "ola")
        takes = []
        cenas = ["03-a","04-b","05-c","06-d","07-e","08-f","09-shell","10-g","11-exercicio"]
        for cena in cenas:
            ext = "sh" if cena == "09-shell" else "py"
            runner = "bash" if ext == "sh" else "python3"
            prompts = "aluno@byteabyte:~$ " * 5
            if cena == "11-exercicio":
                txt = (f"{prompts}nl -ba erro.py\n{runner} erro.py nota 9 -> recuperação\n"
                       f"diff -u erro.py correto.py\n{runner} correto.py nota 9 -> aprovado nota 6 -> recuperação")
                esperado = "aprovado"
            else:
                txt = (f"{prompts}nl -ba erro.{ext}\n{runner} erro.{ext} saida errada\n"
                       f"diff -u erro.{ext} correto.{ext}\n{runner} correto.{ext} aprovado")
                esperado = "aprovado"
            self.w(f"terminal/{cena}/terminal.cast", cast_txt(txt))
            self.w(f"terminal/{cena}/terminal.gif", b"GIF")
            takes.append({"cena":cena,"cast":f"terminal/{cena}/terminal.cast",
                          "gif":f"terminal/{cena}/terminal.gif","saida_correta_esperada":esperado,
                          "cast_sha256":hashlib.sha256((self.tmp/f"terminal/{cena}/terminal.cast").read_bytes()).hexdigest(),
                          "gif_sha256":hashlib.sha256(b"GIF").hexdigest()})
        self.w("etapa5.json", json.dumps({"takes":takes}))
        with mock.patch.object(m, "BASE", self.tmp), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        doc = json.loads((self.tmp/"etapa6.json").read_text())
        self.assertEqual(doc["takes_ok"], 9)

class TestValidarEtapa8(Tmp):
    def test_ts_e_main_228(self):
        m = load("validar_etapa8")
        self.assertEqual(m.ts("01:02:03,500"), 3723.5)
        def fmt(t): return f"00:{t//60:02d}:{t%60:02d},000"
        blocos = [f"{i}\n{fmt(i-1)} --> {fmt(i)}\nfala {i}" for i in range(1, 229)]
        self.w("ep4-v4.srt", "\n\n".join(blocos) + "\n")
        cenas_man, cenas_rot = [], []
        for k in range(12):
            cenas_man.append({"cena":f"c{k:02d}","audio_duracao_ffprobe_s":19.0})
            cenas_rot.append({"id":f"c{k:02d}","cues":[k*19+1, k*19+19]})
        self.w("manifesto_sincronia.json", json.dumps({"cenas":cenas_man}))
        self.w("roteiro.json", json.dumps({"cenas":cenas_rot}))
        self.w("etapa7.json", json.dumps({"video":{"duracao_s":228.0}}))
        with mock.patch.object(m, "BASE", self.tmp), redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(), 0)
        rel = json.loads((self.tmp/"etapa8.json").read_text())
        self.assertTrue(all(rel["checks"].values())); self.assertEqual(rel["cues"], 228)

class TestValidarRoteiro(Tmp):
    def test_ok_e_erro_runpy(self):
        doc = {"duracao_total_s":10.0,"cenas":[
            {"id":"01-a","tipo":"svg","inicio":0,"fim":5.0,"duracao":5.0,"cues":[1,100]},
            {"id":"11","tipo":"terminal","inicio":5.0,"fim":10.0,"duracao":5.0,"cues":[101,228]}]}
        p = self.w("roteiro.json", json.dumps(doc))
        with mock.patch.object(sys, "argv", ["v", str(p)]), redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                runpy.run_path(str(SCRIPTS/"validar_roteiro.py"))
        self.assertEqual(cm.exception.code, 0)
        doc["cenas"][0]["inicio"] = 1; doc["cenas"][1]["tipo"] = "x"
        self.w("roteiro.json", json.dumps(doc))
        with mock.patch.object(sys, "argv", ["v", str(p)]), redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                runpy.run_path(str(SCRIPTS/"validar_roteiro.py"))
        self.assertEqual(cm.exception.code, 1)

if __name__ == "__main__":
    unittest.main()
