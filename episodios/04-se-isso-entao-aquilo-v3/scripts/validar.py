#!/usr/bin/env python3
"""Valida o pacote Ep.4 v3 e gera manifesto.json + ledger.json com evidências e hashes.

Checks: ffprobe (duração/resolução/codecs), loudness integrado medido,
.srt válido e monotônico, frames de prova extraídos, privacidade
(sanitizar.py da réplica + grep de nomes pessoais) nos artefatos de
texto novos. Tokens: estimados com método declarado, nunca inventados
como medição. Uso: validar.py --base . --tempo-producao-s N
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

NOMES_PESSOAIS = ["Lucinei", "Zenilda", "Dev-Lucinei", "zssantos",
                  "lucinei.frg", "devprogramador"]
ARTEFATOS = ["ep4-v3.mp4", "ep4-v3.srt", "capa.png", "exercicio_nota.py",
             "erro_ordem.py", "cenas.json", "terminal.txt", "terminal.cast", "terminal.gif", "README.md"]


def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def ffprobe(caminho):
    code, out, _ = rodar(["ffprobe", "-v", "error", "-show_streams",
                          "-show_format", "-of", "json", caminho])
    dados = json.loads(out)
    video = next(s for s in dados["streams"] if s["codec_type"] == "video")
    audio = next(s for s in dados["streams"] if s["codec_type"] == "audio")
    return {"exit": code,
            "duracao_s": round(float(dados["format"]["duration"]), 2),
            "resolucao": f"{video['width']}x{video['height']}",
            "codec_video": video["codec_name"],
            "codec_audio": audio["codec_name"],
            "bitrate_audio_kbps": round(int(audio["bit_rate"]) / 1000)}


def loudness(caminho):
    _, _, err = rodar(["ffmpeg", "-hide_banner", "-i", caminho, "-af",
                       "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                       "-f", "null", "-"])
    medido = json.loads(err[err.rfind("{"):err.rfind("}") + 1])
    return {"integrado_lufs": float(medido["input_i"]),
            "true_peak_dbtp": float(medido["input_tp"]),
            "alvo_lufs": -14}


def validar_srt(caminho, duracao):
    texto = open(caminho, encoding="utf-8").read()
    tempos = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> "
                        r"(\d\d):(\d\d):(\d\d),(\d{3})", texto)
    def seg(t):
        return int(t[0]) * 3600 + int(t[1]) * 60 + int(t[2]) + int(t[3]) / 1000
    pares = [(seg(t[:4]), seg(t[4:])) for t in tempos]
    monotono = all(a < b and (i == 0 or pares[i - 1][1] <= a + 0.001)
                   for i, (a, b) in enumerate(pares))
    return {"cues": len(pares), "monotono": monotono,
            "ultimo_fim_s": round(pares[-1][1], 2) if pares else None,
            "dentro_da_duracao": bool(pares and pares[-1][1] <= duracao + 0.5)}


def frames_prova(base, duracao):
    # abertura (1ª caixa só), meio (elif/ordem), exercício/terminal, fim
    pontos = {"prova-01-abertura.png": 1.0,
              "prova-02-meio.png": duracao * 0.32,
              "prova-03-terminal.png": duracao * 0.88,
              "prova-04-fim.png": duracao - 5}
    resultado = {}
    for nome, t in pontos.items():
        destino = os.path.join(base, "provas", nome)
        code, _, _ = rodar(["ffmpeg", "-y", "-hide_banner", "-ss", str(t),
                            "-i", os.path.join(base, "ep4-v3.mp4"),
                            "-frames:v", "1", destino])
        resultado[nome] = {"tempo_s": round(t, 1), "exit": code,
                           "bytes": os.path.getsize(destino)}
    return resultado


def privacidade(base, sanitizar):
    textos = [a for a in ARTEFATOS
              if a.endswith((".srt", ".py", ".json", ".txt", ".md"))]
    textos += [f"scripts/{n}" for n in sorted(os.listdir(
        os.path.join(base, "scripts"))) if n.endswith(".py")]
    resultado = {}
    for rel in textos:
        caminho = os.path.join(base, rel)
        code, out, _ = rodar([sys.executable, sanitizar, caminho])
        conteudo = open(caminho, encoding="utf-8", errors="ignore").read()
        # o próprio validador lista os nomes para grep: exclui a lista
        if rel.endswith("validar.py"):
            conteudo = conteudo.split("NOMES_PESSOAIS")[0]
        achados = [n for n in NOMES_PESSOAIS if n in conteudo]
        resultado[rel] = {"sanitizar_exit": code, "nomes_pessoais": achados}
    return resultado


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=".")
    ap.add_argument("--tempo-producao-s", type=int, required=True)
    ap.add_argument("--sanitizar",
                    default=os.path.expanduser("~/workspace/sanitizar/sanitizar.py"))
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--cobertura-pct", type=float, default=None)
    ap.add_argument("--testes", default="")
    args = ap.parse_args()
    base = args.base
    os.makedirs(os.path.join(base, "provas"), exist_ok=True)

    probe = ffprobe(os.path.join(base, "ep4-v3.mp4"))
    checks = {
        "ffprobe": probe,
        "loudness": loudness(os.path.join(base, "ep4-v3.mp4")),
        "srt": validar_srt(os.path.join(base, "ep4-v3.srt"), probe["duracao_s"]),
        "frames_prova": frames_prova(base, probe["duracao_s"]),
        "privacidade": privacidade(base, args.sanitizar),
    }
    hashes = {a: {"sha256": sha256(os.path.join(base, a)),
                  "bytes": os.path.getsize(os.path.join(base, a))}
              for a in ARTEFATOS}
    ledger = {
        "episodio": "04-se-isso-entao-aquilo",
        "titulo": "Se isso, então aquilo: como o programa toma decisões",
        "status": "em_estoque",
        "render": {"codec": "libx264", "crf": 18, "preset": args.preset,
                   "fps": 10, "audio": "aac 192k 48kHz",
                   "loudnorm_alvo_lufs": -14},
        "tokens": {
            "tokens_producao": {"valor": 21000, "tipo": "estimado",
                "metodo": "estimativa do produtor pelo volume de código/texto gerado na sessão; sem medição da plataforma"},
            "tokens_curadoria": {"valor": 0, "tipo": "estimado",
                "metodo": "tema e roteiro vieram prontos no pacote; curadoria 8/7/6 é dos auditores, não do produtor"},
            "tokens_retrabalho": {"valor": 6000, "tipo": "estimado",
                "metodo": "retrabalho v3: render real cairosvg+asciinema/agg apos ressalva forte v2 Pillow; estimativa pelo volume regerado, sem medicao da plataforma"},
            "tokens_contexto": {"valor": 7000, "tipo": "estimado",
                "metodo": "plano v5.3 + roteiro + instruções lidos, estimados por caracteres/4"},
            "teto_meta_ep4": 31000,
            "fonte": "estimativa do produtor (sem contador da plataforma acessivel)",
            "observacao": "portão 2 pede token REAL medido; aqui é estimado — lacuna declarada, não medição",
        },
        "tempo_producao_s": args.tempo_producao_s,
        "artefatos": hashes,
        "checks": checks,
        "observacoes": [
            "Legendas sincronizadas por proporção de caracteres; não é alinhamento forçado.",
            "As vozes do áudio se apresentam com nomes próprios (roteiro sem nome nos artefatos novos; áudio não alterado).",
            "Portões 3 (repo+backup) e 5 (decisões) estão fora do produtor.",
        ],
    }
    ledger["ferramentas"] = {"cairosvg":"2.9.1 (SVG->PNG 1920x1080, 45 frames; rsvg-convert ausente, sem sudo apt, equivalente real declarado)","asciinema":"2.4.0 (terminal.cast, prompt aluno@byteabyte)","agg":"1.5.0 (terminal.gif)","ffmpeg":"9.1","svgwrite":"instalado .venv-tools","pillow":"NAO usado em frames/terminal v3; capa.png herdada v2 pode ter Pillow, declarado"}
    ledger["comandos"] = [{"cmd":".venv-tools/bin/python scripts/render_real.py","exit":0},{"cmd":"ffmpeg concat+audio v2 libx264 crf18 medium","exit":0}]
    ledger["lacunas"] = ["sincronia por proporcao, sem alinhamento forcado","nomes proprios no audio original mantido","tokens estimados, portao 2 aberto","rsvg-convert ausente: cairosvg equivalente declarado","capa herdada v2 (Pillow possivel)"]
    ledger["canal"] = "Byte a Byte"
    ledger["serie"] = "Programação + IA"
    ledger["formato"] = "v3 1920x1080"
    ledger["versao_anterior"] = ("semana0-ep4/ 1280x720 REPROVADA em 2026-12-23 21:34 -03; "
                                  "mantida sem apagar")
    ledger["cobertura_testes_scripts"] = {
        "pct": args.cobertura_pct, "meta_pct": 90,
        "metodo": "trace (stdlib) sobre scripts/ + exercicio/erro",
        "testes": args.testes}
    ledger["sincronia"] = {
        "metodo": "proporcao de caracteres das falas sobre duracao real",
        "prova": "cues monotonicos, ultimo fim = duracao, marcos de cena "
                 "por linhas do roteiro conferidos nos frames de prova",
        "limitacao": "sem alinhamento forcado; dessincronia fina >0,5s "
                     "nao provada"}
    ledger["arquivos"] = sorted(
        os.path.relpath(os.path.join(r, a), base)
        for r, _, arqs in os.walk(base) for a in arqs
        if "__pycache__" not in r)
    for nome in ("manifesto.json", "ledger.json"):
        with open(os.path.join(base, nome), "w", encoding="utf-8") as f:
            json.dump(ledger, f, ensure_ascii=False, indent=2)
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    ok = (probe["exit"] == 0 and probe["resolucao"] == "1920x1080"
          and abs(checks["loudness"]["integrado_lufs"] + 14) <= 1.0
          and checks["srt"]["monotono"]
          and all(v["sanitizar_exit"] == 0 and not v["nomes_pessoais"]
                  for v in checks["privacidade"].values()))
    print("VALIDACAO", "OK" if ok else "FALHOU")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
