#!/usr/bin/env python3
"""Skill04: clipe visual == duracao audio cena; cache por hash dos inputs; loudnorm UMA vez no final concatenado; .srt por offset acumulado (ffprobe)."""
import hashlib, json, subprocess, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from build_audio import duracao, parse_srt, srt_offset_acumulado


def hash_inputs(*caminhos):
    h = hashlib.sha256()
    for c in caminhos:
        h.update(str(c).encode()); h.update(pathlib.Path(c).read_bytes())
    return h.hexdigest()

import pathlib
def com_cache(nome, inputs, saida, produzir):
    """Cache idempotente: hash inputs por cena; hit nao re-renderiza."""
    registro = RAIZ / "cenas/cache.json"
    cache = json.loads(registro.read_text()) if registro.exists() else {}
    chave = hash_inputs(*inputs)
    if cache.get(nome) == chave and pathlib.Path(saida).exists():
        print(nome, "CACHE HIT", chave[:12]); return "hit"
    produzir()
    cache[nome] = chave
    registro.write_text(json.dumps(cache, indent=2))
    print(nome, "CACHE MISS renderizado", chave[:12]); return "miss"

def rodar(cmd):
    print("+", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)

def main():
    d1 = duracao(RAIZ / "cenas/cena_01.wav")
    def _cena01():
        rodar(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(RAIZ / "frame_svg.png"),
            "-i", str(RAIZ / "cenas/cena_01.wav"), "-t", f"{d1:.3f}", "-r", "30",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(RAIZ / "cenas/cena_01.mp4")])
    r1 = com_cache("cena_01", [RAIZ/"frame_svg.png", RAIZ/"cenas/cena_01.wav"],
                   RAIZ/"cenas/cena_01.mp4", _cena01)
    d2 = duracao(RAIZ / "cenas/cena_02.wav")
    def _cena02():
        rodar(["ffmpeg", "-y", "-v", "error", "-i", str(RAIZ / "cenas/terminal.gif"),
            "-i", str(RAIZ / "cenas/cena_02.wav"), "-filter_complex",
            "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0F1115,fps=30,"
            f"tpad=stop_mode=clone:stop_duration={d2:.3f},trim=duration={d2:.3f}[v]",
            "-map", "[v]", "-map", "1:a", "-t", f"{d2:.3f}",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(RAIZ / "cenas/cena_02.mp4")])
    r2 = com_cache("cena_02", [RAIZ/"cenas/terminal.gif", RAIZ/"cenas/cena_02.wav"],
                   RAIZ/"cenas/cena_02.mp4", _cena02)
    lista = RAIZ / "cenas/concat.txt"
    lista.write_text("file 'cena_01.mp4'\nfile 'cena_02.mp4'\n")
    # concat sem loudnorm por cena; loudnorm UMA vez no final
    rodar(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(RAIZ / "teste_sync.mp4")])
    # .srt final por offset acumulado das duracoes reais (ffprobe)
    origem = RAIZ.parent / "semana0-ep4-v3/ep4-v3.srt"
    cues = parse_srt(origem.read_text())
    c1 = [(i, f, t) for i, f, t in cues[:4]]
    base2 = cues[190][0]
    c2 = [(i-base2, f-base2, t) for i, f, t in cues[190:196]]
    (RAIZ / "teste_sync.srt").write_text(srt_offset_acumulado([(d1, c1), (d2, c2)]))
    prova = {"cache": {"cena_01": r1, "cena_02": r2},
             "loudnorm": "uma vez no final: loudnorm=I=-14:TP=-1.5:LRA=11",
             "srt_offset_acumulado_s": {"cena_01": 0.0, "cena_02": round(d1, 3)}}
    for nome in ("cena_01", "cena_02"):
        da = duracao(RAIZ / f"cenas/{nome}.wav"); dv = duracao(RAIZ / f"cenas/{nome}.mp4")
        prova[nome] = {"duracao_audio_s": round(da, 3), "duracao_video_s": round(dv, 3),
                       "diferenca_s": round(abs(da - dv), 3)}
        print(nome, prova[nome])
    prova["teste_sync_s"] = round(duracao(RAIZ / "teste_sync.mp4"), 3)
    (RAIZ / "prova_sync.json").write_text(json.dumps(prova, indent=2))
    assert all(prova[n]["diferenca_s"] <= 0.05 for n in ("cena_01", "cena_02")), prova
    print("PROVA SYNC OK cache", r1, r2)

if __name__ == "__main__":
    main()
