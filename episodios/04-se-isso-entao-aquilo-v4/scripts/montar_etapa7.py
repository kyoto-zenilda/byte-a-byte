#!/usr/bin/env python3
"""Etapa 7 Ep.4 v4: montagem audio-driven.
Degrau 1 (--manifesto): corta audio por cena (Rota B, master v3), ffprobe exato,
planeja frames de video travados = audio (delta <= meio frame) e grava
manifesto_sincronia.json. Degrau 2 (padrao): monta clipes, concatena,
loudnorm so no final (-14 LUFS), legendas por offset acumulado, etapa7.json
+ sentinela. Sem Pillow."""
import hashlib, json, math, re, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
MASTER = BASE.parent / "semana0-ep4-v3" / "ep4-v3.mp4"
SRT_V3 = BASE.parent / "semana0-ep4-v3" / "ep4-v3.srt"
FPS = 30
BG = "0x0F1115"

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FALHOU:", " ".join(map(str, cmd))); print(r.stderr[-3000:]); sys.exit(r.returncode)
    return r

def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration",
             "-of", "json", str(path)])
    return json.loads(r.stdout)

def dur(path):
    return float(probe(path)["format"]["duration"])

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def alocar_frames(total_frames, pesos):
    """Maior resto: soma exata = total_frames."""
    bruto = [total_frames * p / sum(pesos) for p in pesos]
    base = [max(1, math.floor(b)) for b in bruto]
    resto = total_frames - sum(base)
    ordem = sorted(range(len(pesos)), key=lambda i: bruto[i] - math.floor(bruto[i]), reverse=True)
    i = 0
    while resto > 0:
        base[ordem[i % len(ordem)]] += 1; resto -= 1; i += 1
    while resto < 0:
        j = max(range(len(base)), key=lambda k: base[k])
        base[j] -= 1; resto += 1
    return base

def segmentos(cena, audio_dur):
    """Lista (tipo, caminho, peso_segundos). Terminal em velocidade natural."""
    cid = cena["id"]
    gif = BASE / "terminal" / cid / "terminal.gif"
    svg = [( "img", BASE / "frames" / f"{cid}-etapa{e:02d}.png") for e in range(1, 5)]
    if cena["tipo"] == "terminal":  # 11: codigo -> terminal -> frame final
        g = dur(gif); resto = audio_dur - g
        return [("img", BASE / "frames" / f"{cid}-codigo.png", resto / 2),
                ("gif", gif, g),
                ("img", BASE / "frames" / f"{cid}-terminal.png", resto / 2)]
    if gif.exists():  # svg progressivo + take terminal natural
        g = dur(gif); resto = audio_dur - g
        return [(t, p, resto / 4) for t, p in svg] + [("gif", gif, g)]
    return [(t, p, audio_dur / 4) for t, p in svg]

def degrau1():
    roteiro = json.loads((BASE / "roteiro.json").read_text())
    (BASE / "audio").mkdir(exist_ok=True)
    cenas = []
    for cena in roteiro["cenas"]:
        wav = BASE / "audio" / f"{cena['id']}.wav"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(cena["inicio"]), "-t", str(cena["duracao"]),
             "-i", str(MASTER), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(wav)])
        ad = dur(wav)
        frames = round(ad * FPS)
        vd = frames / FPS
        segs = segmentos(cena, ad)
        seg_frames = alocar_frames(frames, [s[2] for s in segs])
        cenas.append({
            "cena": cena["id"], "tipo": cena["tipo"],
            "corte_master_s": [cena["inicio"], cena["fim"]],
            "audio": f"audio/{cena['id']}.wav", "audio_sha256": sha(wav),
            "audio_duracao_ffprobe_s": round(ad, 6),
            "video_frames_planejados": frames, "fps": FPS,
            "video_duracao_planejada_s": round(vd, 6),
            "delta_planejado_s": round(abs(ad - vd), 6),
            "segmentos": [{"tipo": t, "fonte": str(p.relative_to(BASE)),
                           "frames": f, "duracao_s": round(f / FPS, 6)}
                          for (t, p, _), f in zip(segs, seg_frames)],
        })
        print(cena["id"], "audio", round(ad, 3), "frames", frames, "delta", round(abs(ad - vd), 4))
    man = {
        "etapa": 7, "degrau": 1, "status": "done",
        "metodo_prova": ("audio por cena cortado do master v3 (Rota B) e medido com ffprobe "
                         "(amostras PCM 48kHz); video travado em frames=round(audio*30fps), "
                         "delta maximo teorico meio frame=0,0167s; segmentos por maior resto "
                         "somando exatamente os frames da cena. Nao e proporcao estimada."),
        "master": "../semana0-ep4-v3/ep4-v3.mp4", "master_sha256": sha(MASTER),
        "fps": FPS, "limite_delta_s": 0.05,
        "delta_max_planejado_s": max(c["delta_planejado_s"] for c in cenas),
        "duracao_total_audio_s": round(sum(c["audio_duracao_ffprobe_s"] for c in cenas), 6),
        "cenas": cenas,
        "comando": "python3 scripts/montar_etapa7.py --manifesto", "exit": 0,
    }
    assert man["delta_max_planejado_s"] <= 0.05
    (BASE / "manifesto_sincronia.json").write_text(json.dumps(man, ensure_ascii=False, indent=2))
    print("MANIFESTO done delta_max", man["delta_max_planejado_s"],
          "sha256", sha(BASE / "manifesto_sincronia.json"))
    return man

def montar_clipe(cena_man):
    cid = cena_man["cena"]
    out = BASE / "clipes" / f"{cid}.mp4"
    out.parent.mkdir(exist_ok=True)
    if out.exists():  # resume: reutiliza clipe integro ja montado
        try:
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "stream=codec_type,duration", "-of", "json", str(out)],
                               capture_output=True, text=True)
            v = next(s for s in json.loads(r.stdout)["streams"] if s["codec_type"] == "video")
            if abs(float(v["duration"]) - cena_man["video_duracao_planejada_s"]) <= 0.05:
                print(cid, "clipe reutilizado (resume)"); return out
        except Exception:
            pass
    inputs, filtros = [], []
    for i, seg in enumerate(cena_man["segmentos"]):
        src = BASE / seg["fonte"]; f = seg["frames"]
        if seg["tipo"] == "img":
            inputs += ["-loop", "1", "-framerate", str(FPS), "-i", str(src)]
        else:
            inputs += ["-i", str(src)]
        filtros.append(
            f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color={BG},fps={FPS},"
            f"tpad=stop_mode=clone:stop_duration=60,trim=end_frame={f},setpts=N/({FPS}*TB),"
            f"format=yuv420p[v{i}]")
    n = len(cena_man["segmentos"])
    filtros.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vout]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", str(BASE / cena_man["audio"]),
         "-filter_complex", ";".join(filtros), "-map", "[vout]", "-map", f"{n}:a",
         "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-r", str(FPS),
         "-c:a", "pcm_s16le", "-video_track_timescale", "30000", str(out)])
    return out

def parse_srt(texto):
    cues = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        linhas = bloco.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", linhas[1])
        g = [int(x) for x in m.groups()]
        ini = g[0]*3600+g[1]*60+g[2]+g[3]/1000; fim = g[4]*3600+g[5]*60+g[6]+g[7]/1000
        cues.append((ini, fim, "\n".join(linhas[2:])))
    return cues

def fmt_srt(t):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def legendas(man):
    roteiro = json.loads((BASE / "roteiro.json").read_text())
    cues = parse_srt(SRT_V3.read_text())
    out, offset_acum, idx = [], 0.0, 1
    for cena, cm in zip(roteiro["cenas"], man["cenas"]):
        desloc = offset_acum - cena["inicio"]  # offset acumulado ffprobe
        for ini, fim, txt in cues[cena["cues"][0]-1:cena["cues"][1]]:
            out.append(f"{idx}\n{fmt_srt(ini+desloc)} --> {fmt_srt(fim+desloc)}\n{txt}\n"); idx += 1
        offset_acum += cm["audio_duracao_ffprobe_s"]
    p = BASE / "ep4-v4.srt"; p.write_text("\n".join(out))
    return p, idx - 1

def degrau2(man):
    clipes = []
    for cm in man["cenas"]:
        c = montar_clipe(cm); clipes.append(c)
        p = probe(c)
        v = next(s for s in p["streams"] if s["codec_type"] == "video")
        a = next(s for s in p["streams"] if s["codec_type"] == "audio")
        cm["clipe"] = f"clipes/{cm['cena']}.mp4"; cm["clipe_sha256"] = sha(c)
        cm["video_duracao_real_s"] = round(float(v["duration"]), 6)
        cm["audio_duracao_real_s"] = round(float(a["duration"]), 6)
        cm["delta_real_s"] = round(abs(float(v["duration"]) - float(a["duration"])), 6)
        print(cm["cena"], "clipe delta_real", cm["delta_real_s"])
    lista = BASE / "clipes" / "concat.txt"
    lista.write_text("".join(f"file '{c.name}'\n" for c in clipes))
    bruto = BASE / "clipes" / "ep4-v4-bruto.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
         "-c", "copy", str(bruto)])
    # loudnorm so no final, duas passadas
    r = run(["ffmpeg", "-i", str(bruto), "-vn", "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    med = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}")+1])
    final = BASE / "ep4-v4.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-c:v", "copy",
         "-af", (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={med['input_i']}:"
                 f"measured_TP={med['input_tp']}:measured_LRA={med['input_lra']}:"
                 f"measured_thresh={med['input_thresh']}:offset={med['target_offset']}:linear=true"),
         "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(final)])
    r = run(["ffmpeg", "-i", str(final), "-vn", "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    med_final = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}")+1])
    srt, n_cues = legendas(man)
    p = probe(final)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    rel = {
        "etapa": 7, "status": "done",
        "escopo": "montagem audio-driven completa (12 cenas), loudnorm so final, legendas offset acumulado",
        "manifesto_sincronia": "manifesto_sincronia.json",
        "manifesto_sha256": sha(BASE / "manifesto_sincronia.json"),
        "delta_max_planejado_s": man["delta_max_planejado_s"],
        "delta_max_real_clipes_s": max(c["delta_real_s"] for c in man["cenas"]),
        "limite_delta_s": 0.05, "cenas": man["cenas"],
        "video": {"arquivo": "ep4-v4.mp4", "sha256": sha(final),
                  "bytes": final.stat().st_size,
                  "duracao_s": round(float(p["format"]["duration"]), 6),
                  "largura": v["width"], "altura": v["height"], "fps": FPS},
        "loudness_final_lufs": float(med_final["input_i"]),
        "loudnorm_medicao_bruto": med,
        "legendas": {"arquivo": "ep4-v4.srt", "cues": n_cues, "sha256": sha(srt),
                     "metodo": "offset acumulado pelas duracoes ffprobe do audio por cena"},
        "ressalvas": ["audio Rota B: nomes no audio original persistem (declarado v3)",
                      "terminal em velocidade natural; svg progressivo preenche o restante da cena",
                      "cena 11: codigo + terminal + frame final do terminal"],
        "comando": "python3 scripts/montar_etapa7.py", "exit": 0,
    }
    assert rel["delta_max_real_clipes_s"] <= 0.05 and v["width"] == 1920 and v["height"] == 1080
    (BASE / "etapa7.json").write_text(json.dumps(rel, ensure_ascii=False, indent=2))
    sent = {"etapa": 7, "status": "done", "artefato": "etapa7.json",
            "sha256": sha(BASE / "etapa7.json"),
            "video": "ep4-v4.mp4", "video_sha256": rel["video"]["sha256"],
            "delta_max_real_s": rel["delta_max_real_clipes_s"],
            "loudness_final_lufs": rel["loudness_final_lufs"],
            "comando": "python3 scripts/montar_etapa7.py", "exit": 0,
            "proximo_passo": "aguardar despacho etapa 8 (nao avancar)"}
    (BASE / "etapa-07.done.json").write_text(json.dumps(sent, ensure_ascii=False, indent=2))
    print("ETAPA7 done", json.dumps(sent))

if __name__ == "__main__":
    man = degrau1()
    if "--manifesto" not in sys.argv:
        degrau2(man)
