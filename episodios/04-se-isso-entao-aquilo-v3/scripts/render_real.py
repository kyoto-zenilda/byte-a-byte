#!/usr/bin/env python3
"""Render real v3: cairosvg SVG->PNG; asciinema+agg terminal real. Sem Pillow."""
import glob, os, subprocess, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run(cmd, **kw):
    print("+", " ".join(cmd)); r = subprocess.run(cmd, cwd=BASE, **kw)
    print("exit", r.returncode)
    if r.returncode: raise SystemExit(r.returncode)
    return r

def render_svgs():
    import cairosvg
    n = 0
    for svg in sorted(glob.glob(os.path.join(BASE, "frames", "*.svg"))):
        if os.path.basename(svg).startswith("11-exercicio"):
            continue  # cena terminal: captura real, nao desenho
        cairosvg.svg2png(url=svg, write_to=svg[:-4] + ".png",
                         output_width=1920, output_height=1080)
        n += 1
    print(f"cairosvg: {n} frames 1920x1080")
    return n

def terminal_real():
    cast = os.path.join(BASE, "terminal.cast")
    if os.path.exists(cast): os.remove(cast)
    env = dict(os.environ, PS1="aluno@byteabyte:~$ ", HOME="/tmp", USER="aluno", HOSTNAME="byteabyte")
    run([os.path.join(BASE, ".venv-tools/bin/asciinema"), "rec", "--overwrite",
         "--cols", "100", "--rows", "28", "--command",
         f"{sys.executable} scripts/terminal_driver.py", cast], env=env)
    run([os.path.join(BASE, "bin/agg"), "--cols", "100", "--rows", "28",
         "--font-size", "26", "--speed", "1", cast,
         os.path.join(BASE, "terminal.gif")])
    # extrai frames reais do GIF e compoe 1920x1080 com ffmpeg (pad, sem desenhar)
    tmp = os.path.join(BASE, "frames", "_term"); os.makedirs(tmp, exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(BASE, "terminal.gif"),
         "-vf", "fps=2", os.path.join(tmp, "t%03d.png")])
    frames = sorted(glob.glob(os.path.join(tmp, "t*.png")))
    print(f"agg frames extraidos: {len(frames)}")
    # 19 slots da cena 11: distribui frames reais, ultimo repete
    for i in range(19):
        src = frames[min(len(frames) - 1, i * len(frames) // 19)]
        dst = os.path.join(BASE, "frames", f"11-exercicio-{i+1:02d}.png")
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf",
             "scale=1600:-2:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x101418",
             dst])
    return len(frames)

if __name__ == "__main__":
    render_svgs(); terminal_real(); print("RENDER_REAL OK")
