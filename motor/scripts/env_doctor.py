#!/usr/bin/env python3
"""Skill 01: diagnostica ambiente, fonte efetiva+fallback, versao+sha256 binarios."""
import hashlib, json, shutil, subprocess
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
PS1 = "aluno@byteabyte:~$ "

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()

def versao(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        linhas = (out.stdout + out.stderr).strip().splitlines()
        return linhas[0] if linhas else None
    except Exception:
        return None

def fonte_efetiva(nome):
    """Retorna familia/arquivo que o sistema realmente resolve (sem troca silenciosa)."""
    try:
        out = subprocess.check_output(
            ["fc-match", "-f", "%{family}|%{file}", nome], text=True).strip()
        familia, arquivo = out.split("|", 1)
    except Exception:
        return {"solicitada": nome, "efetiva": None, "arquivo": None, "fallback": True}
    return {"solicitada": nome, "efetiva": familia, "arquivo": arquivo,
            "fallback": nome.lower() not in familia.lower()}

def binario(nome, caminho=None, args=("--version",)):
    p = caminho or shutil.which(nome)
    if not p or not Path(p).exists():
        return {"presente": False, "caminho": None, "versao": None, "sha256": None}
    return {"presente": True, "caminho": str(p),
            "versao": versao([str(p), *args]), "sha256": sha256(p)}

def diagnostico():
    fontes = {n: fonte_efetiva(n) for n in ("Inter", "JetBrains Mono", "DejaVu Sans", "monospace")}
    # fonte efetiva do template SVG (declarada, nao presumida)
    tpl = (RAIZ / "templates/card_16x9.svg").read_text()
    fonte_template = "DejaVu Sans" if "DejaVu Sans" in tpl else None
    ferramentas = {
        "python3": binario("python3"),
        "ffmpeg": binario("ffmpeg", args=("-version",)),
        "ffprobe": binario("ffprobe", args=("-version",)),
        "rsvg-convert": binario("rsvg-convert"),
        "agg": binario("agg", RAIZ / "bin/agg"),
        "nl": binario("nl"),
        "bat": binario("bat"),
    }
    faltantes = [n for n, b in ferramentas.items() if not b["presente"]]
    return {
        "status": "pronto" if all(ferramentas[n]["presente"] for n in
                                   ("python3", "ffmpeg", "ffprobe", "agg")) else "bloqueado",
        "ps1": PS1, "sanitizado": True,
        "fonte_template_svg": fonte_template,
        "fontes": fontes,
        "fonte_efetiva_svg": fontes.get(fonte_template),
        "ferramentas": ferramentas,
        "faltantes": faltantes,
        "equivalentes_declarados": {"rsvg-convert": "cairosvg 2.9.1 (venv isolada)"
                                    if not ferramentas["rsvg-convert"]["presente"] else None},
    }

def main():
    d = diagnostico()
    (RAIZ / "env_status.json").write_text(json.dumps(d, indent=2, ensure_ascii=False))
    print(json.dumps({"status": d["status"], "ps1": d["ps1"],
                      "fonte_efetiva_svg": d["fonte_efetiva_svg"],
                      "faltantes": d["faltantes"]}, ensure_ascii=False))
    return 0 if d["status"] == "pronto" else 1

if __name__ == "__main__":
    raise SystemExit(main())
