#!/usr/bin/env python3
"""Renderiza o Ep.4 v2 (Byte a Byte, 1920x1080): cenas progressivas + terminal com erro e correção reais + áudio -14 LUFS.

Determinístico a partir de cenas.json, roteiro e áudio editado.
Terminal: executa erro_ordem.py (erro) e exercicio_nota.py (correção) de verdade e captura as saídas reais
(prompt sanitizado, sem usuário/host/caminho). Loudness: loudnorm em
duas passagens (mede, depois aplica com os valores medidos).
Uso: renderizar.py --audio audio.mp3 --roteiro roteiro.txt --base .
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler_falas, tempos_proporcionais, tempo_cena  # noqa: E402
import gerar_cenas  # noqa: E402
import gerar_legendas  # noqa: E402

REVELA_CENA_S = 2.0
REVELA_TERMINAL_S = 2.5


def rodar(cmd):
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"comando falhou exit={r.returncode}: {cmd[0]}")
    return r


def duracao_audio(caminho):
    r = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", caminho])
    return float(r.stdout.strip())


def _trecho(base, arquivo, marcador_ini, marcador_fim):
    with open(os.path.join(base, arquivo), encoding="utf-8") as f:
        codigo = [l.rstrip("\n") for l in f]
    ini = next(i for i, l in enumerate(codigo) if marcador_ini in l)
    fim = next(i for i, l in enumerate(codigo) if marcador_fim in l)
    return codigo[ini:fim + 1]


def linhas_terminal(base):
    """Erro real (ordem errada) + correção real, saídas executadas."""
    erro = os.path.join(base, "erro_ordem.py")
    exercicio = os.path.join(base, "exercicio_nota.py")
    saida_erro = rodar([sys.executable, erro, "9"]).stdout
    saida_ok = rodar([sys.executable, exercicio, "9", "6", "3", "7"]).stdout
    linhas = ["# ERRO: pergunta fraca primeiro",
              "$ python3 erro_ordem.py 9"]
    linhas += _trecho(base, "erro_ordem.py", "if nota >= 5",
                      'return "aprovado"')
    linhas += [l + "   <- ERRO: era para aprovar!"
               for l in saida_erro.splitlines() if l.strip()]
    linhas += ["# CORREÇÃO: pergunta forte primeiro",
               "$ python3 exercicio_nota.py 9 6 3 7"]
    linhas += _trecho(base, "exercicio_nota.py", "if nota >= 7",
                      'return "reprovado"')
    linhas += [l for l in saida_ok.splitlines() if l.strip()]
    return linhas


def lista_concat(cfg, manifesto, tempos, frames_dir, destino):
    """Concat demuxer: cada frame com duração; último frame repetido."""
    entradas = []
    for cena in cfg["cenas"]:
        inicio, fim = tempo_cena(cena, tempos)
        duracao = fim - inicio
        frames = manifesto[cena["id"]]
        passo = (REVELA_TERMINAL_S if cena.get("layout") == "terminal"
                 else REVELA_CENA_S)
        for i, nome in enumerate(frames):
            if i < len(frames) - 1:
                d = min(passo, duracao / len(frames))
            else:
                d = duracao - passo * (len(frames) - 1)
                d = max(d, duracao / len(frames))
            entradas.append((os.path.join(frames_dir, nome), d))
    with open(destino, "w", encoding="utf-8") as f:
        for caminho, d in entradas:
            f.write(f"file '{os.path.abspath(caminho)}'\n")
            f.write(f"duration {d:.3f}\n")
        f.write(f"file '{os.path.abspath(entradas[-1][0])}'\n")
    return sum(d for _, d in entradas)


def medir_loudnorm(audio):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", audio, "-af",
         "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    texto = r.stderr
    ini = texto.rfind("{")
    medido = json.loads(texto[ini:texto.rfind("}") + 1])
    print("loudnorm medido:", json.dumps(medido))
    return medido


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--roteiro", required=True)
    ap.add_argument("--base", default=".")
    ap.add_argument("--preset", default="medium")
    args = ap.parse_args()
    base = args.base
    with open(os.path.join(base, "cenas.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    duracao = duracao_audio(args.audio)
    falas = ler_falas(args.roteiro)
    tempos = tempos_proporcionais(falas, duracao)

    terminal = linhas_terminal(base)
    with open(os.path.join(base, "terminal.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(terminal) + "\n")
    manifesto = gerar_cenas.gerar(cfg, terminal,
                                  os.path.join(base, "frames"))
    gerar_cenas.desenhar_capa(cfg).save(os.path.join(base, "capa.png"))
    with open(os.path.join(base, "ep4-v3.srt"), "w", encoding="utf-8") as f:
        f.write(gerar_legendas.gerar_srt(falas, duracao))
    total = lista_concat(cfg, manifesto, tempos,
                         os.path.join(base, "frames"),
                         os.path.join(base, "concat.txt"))
    print(f"duracao_audio={duracao:.2f}s duracao_cenas={total:.2f}s "
          f"cenas={len(cfg['cenas'])} falas={len(falas)}")

    m = medir_loudnorm(args.audio)
    filtro = (f"loudnorm=I=-14:TP=-1.5:LRA=11"
              f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
              f":measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}"
              f":offset={m['target_offset']}:linear=true"
              # correção medida: loudnorm sozinho entregou -14,99 LUFS
              # neste áudio; +1 dB com limitador em -1,5 dBTP fecha -14
              ",volume=1.0dB,alimiter=limit=0.84:level=false")
    saida = os.path.join(base, "ep4-v3.mp4")
    rodar(["ffmpeg", "-y", "-hide_banner", "-f", "concat", "-safe", "0",
           "-i", os.path.join(base, "concat.txt"),
           "-i", args.audio,
           "-vf", "fps=10,format=yuv420p",
           "-af", filtro,
           "-c:v", "libx264", "-crf", "18", "-preset", args.preset,
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-t", f"{duracao:.3f}", "-movflags", "+faststart", saida])
    print(f"video={saida} preset={args.preset}")


if __name__ == "__main__":
    main()
