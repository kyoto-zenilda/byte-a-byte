#!/usr/bin/env python3
"""Etapa 3: diagramas.json -> frames SVG/PNG progressivos via motor-v4."""
import hashlib, importlib.util, json, sys
from pathlib import Path
from xml.sax.saxutils import escape

V4 = Path(__file__).resolve().parent.parent
MOTOR = V4.parent / "motor-v4"
spec = importlib.util.spec_from_file_location("render_svg", MOTOR / "scripts/render_svg.py")
rs = importlib.util.module_from_spec(spec); spec.loader.exec_module(rs)

def montar_progressivo(dados, etapa):
    """etapa 1..len(cards): cards futuros opacity 0.35 + tracejado."""
    tpl = (MOTOR / "templates/card_16x9.svg").read_text()
    cards = []
    for i, c in enumerate(dados["cards"]):
        x = 120 + (i % 2) * 860; y = 300 + (i // 2) * 300
        ativo = i < etapa
        op = "1" if ativo else "0.35"
        dash = "" if ativo else ' stroke-dasharray="14 10"'
        cards.append(
            f'<g opacity="{op}"><rect x="{x}" y="{y}" width="820" height="240" rx="24" '
            f'fill="#181C24" stroke="{c["cor"]}" stroke-width="6"{dash}/>'
            f'<text x="{x+40}" y="{y+100}" font-family="DejaVu Sans" font-size="46" '
            f'font-weight="bold" fill="{c["cor"]}">{escape(c["titulo"])}</text>'
            f'<text x="{x+40}" y="{y+170}" font-family="DejaVu Sans" font-size="38" '
            f'fill="#FFFFFF">{escape(c["texto"])}</text></g>')
    return (tpl.replace("{{TITULO}}", escape(dados["titulo"]))
               .replace("{{SUBTITULO}}", escape(dados["subtitulo"]))
               .replace("{{CARDS}}", "\n".join(cards)))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    roteiro = json.loads((V4 / "roteiro.json").read_text())
    diagramas = json.loads((V4 / "diagramas.json").read_text())
    cenas_svg = [c["id"] for c in roteiro["cenas"] if c["tipo"] == "svg"]
    erros = []
    if set(diagramas) != set(cenas_svg):
        erros.append(f"cenas divergem: diagramas={sorted(diagramas)} roteiro_svg={cenas_svg}")
    frames_dir = V4 / "frames"; frames_dir.mkdir(exist_ok=True)
    import cairosvg
    arquivos, medidas_todas, max_caixas = [], {}, 0
    for cena_id in cenas_svg:
        dados = diagramas.get(cena_id, {})
        e = rs.validar_schema(dados)
        if not e:
            e2, medidas = rs.validar_larguras(dados); e += e2
            medidas_todas[cena_id] = medidas
        if e:
            erros += [f"{cena_id}: {x}" for x in e]; continue
        max_caixas = max(max_caixas, len(dados["cards"]))
        for etapa in range(1, len(dados["cards"]) + 1):
            svg = montar_progressivo(dados, etapa)
            ev = rs.validar(svg)
            if ev:
                erros += [f"{cena_id} etapa{etapa}: {x}" for x in ev]; continue
            nome = f"{cena_id}-etapa{etapa:02d}"
            svg_p, png_p = frames_dir / f"{nome}.svg", frames_dir / f"{nome}.png"
            svg_p.write_text(svg)
            cairosvg.svg2png(bytestring=svg.encode(), write_to=str(png_p),
                             output_width=1920, output_height=1080)
            arquivos.append({"cena": cena_id, "etapa": etapa,
                             "svg": f"frames/{nome}.svg", "png": f"frames/{nome}.png",
                             "sha256_svg": sha(svg_p), "sha256_png": sha(png_p)})
    if erros:
        print("ERRO gerar_diagramas:", "; ".join(erros), file=sys.stderr); return 1
    manifesto = {
        "etapa": 3, "cenas_svg": cenas_svg, "frames": len(arquivos),
        "max_caixas_encontradas": max_caixas, "paleta_validada": True,
        "paleta": rs.PALETA, "progressivo": "etapa k: cards>k opacity 0.35 + tracejado; frame0 nunca final",
        "render": "cairosvg (equivalente declarado, rsvg-convert ausente) via motor-v4 render_svg.py template travado + medicao largura TTF",
        "comando": "motor-v4/.venv-tools/bin/python semana0-ep4-v4/scripts/gerar_diagramas.py",
        "exit_code": 0, "arquivos": arquivos, "medidas_texto": medidas_todas,
        "hashes_sha256": {"diagramas.json": sha(V4 / "diagramas.json"),
                          "roteiro.json": sha(V4 / "roteiro.json")},
    }
    (V4 / "svg_manifest.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n")
    print(f"OK {len(cenas_svg)} cenas svg, {len(arquivos)} frames progressivos, max_caixas={max_caixas}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
