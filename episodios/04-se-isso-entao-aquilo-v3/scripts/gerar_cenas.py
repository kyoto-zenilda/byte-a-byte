#!/usr/bin/env python3
"""Gera frames PNG 1920x1080 + SVGs fonte 1920x1080 de diagrama progressivo + terminal + capa.

Determinístico: mesma entrada (cenas.json + linhas de terminal) gera os
mesmos frames. Caixas surgem uma a uma; o frame inicial nunca mostra o
diagrama final. Uso:
  gerar_cenas.py --cenas cenas.json --saida frames/ --terminal terminal.txt
  gerar_cenas.py --capa capa.png
"""
import argparse
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FUNDO = (15, 23, 42)
PAINEL = (30, 41, 59)
BORDA = (51, 65, 85)
TEXTO = (241, 245, 249)
SUAVE = (148, 163, 184)
DESTAQUE = (45, 212, 191)
AMBAR = (251, 191, 36)
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTE_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONTE_MB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def base(titulo, subtitulo, canal, episodio):
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 15], fill=DESTAQUE)
    d.text((96, 66), titulo, font=fonte(FONTE_B, 69), fill=TEXTO)
    d.text((96, 156), subtitulo, font=fonte(FONTE, 42), fill=SUAVE)
    d.text((96, H - 78), f"{canal}  •  {episodio}",
           font=fonte(FONTE, 33), fill=SUAVE)
    return img, d


def caixa(d, x, y, w, h, rotulo, sub, ativa, mono=False):
    cor_borda = DESTAQUE if ativa else BORDA
    d.rounded_rectangle([x, y, x + w, y + h], radius=27,
                        fill=PAINEL, outline=cor_borda, width=4 if ativa else 2)
    tamanho = 48 if mono else 51
    f_rot = fonte(FONTE_MB if mono else FONTE_B, tamanho)
    while tamanho > 30 and d.textlength(rotulo, font=f_rot) > w - 48:
        tamanho -= 2
        f_rot = fonte(FONTE_MB if mono else FONTE_B, tamanho)
    linhas = [rotulo] if d.textlength(rotulo, font=f_rot) <= w - 48 \
        else textwrap.wrap(rotulo, width=max(15, (w - 48) // 27))
    ty = y + (h - len(linhas) * 60 - (51 if sub else 0)) // 2
    for linha in linhas:
        tw = d.textlength(linha, font=f_rot)
        d.text((x + (w - tw) / 2, ty), linha, font=f_rot, fill=TEXTO)
        ty += 60
    if sub:
        f_sub = fonte(FONTE, 36)
        tw = d.textlength(sub, font=f_sub)
        d.text((x + (w - tw) / 2, ty + 2), sub, font=f_sub, fill=AMBAR)


def seta(d, x1, y1, x2, y2):
    d.line([x1, y1, x2, y2], fill=SUAVE, width=4)
    d.polygon([(x2 - 15, y2 - 24), (x2 + 15, y2 - 24), (x2, y2)], fill=SUAVE)


def desenhar_cena(cfg, cena, visiveis):
    img, d = base(cena["titulo"], cena["subtitulo"],
                  cfg["titulo_canal"], cfg["episodio"])
    caixas = cena["caixas"][:visiveis]
    layout = cena.get("layout", "fluxo")
    topo, area_h = 255, 705
    if layout == "ramificacao" and caixas:
        # pergunta no topo, caminhos em linha abaixo
        caixa(d, 585, topo, 750, 165, caixas[0][0], caixas[0][1], visiveis == 1)
        resto = caixas[1:]
        if resto:
            n = len(cena["caixas"]) - 1
            bw = min(540, (W - 192 - (n - 1) * 48) // n)
            x0 = (W - (n * bw + (n - 1) * 48)) // 2
            for i, (rot, sub) in enumerate(resto):
                x = x0 + i * (bw + 48)
                seta(d, W // 2, topo + 165, x + bw // 2, topo + 315)
                caixa(d, x, topo + 321, bw, 225, rot, sub,
                      i == len(resto) - 1)
    elif layout == "codigo":
        bw, bh = 1230, 117
        x = (W - bw) // 2
        n = len(cena["caixas"])
        gap = (area_h - n * bh) // max(n - 1, 1)
        for i, (rot, sub) in enumerate(caixas):
            y = topo + i * (bh + gap)
            caixa(d, x, y, bw, bh, rot, "", i == len(caixas) - 1, mono=True)
            if sub:
                d.text((x + bw + 27, y + 39), sub, font=fonte(FONTE, 33),
                       fill=SUAVE)
    else:  # fluxo vertical
        n = len(cena["caixas"])
        bh = 108 if n > 4 else 132
        bw = 1140
        x = (W - bw) // 2
        gap = (area_h - n * bh) // max(n - 1, 1)
        for i, (rot, sub) in enumerate(caixas):
            y = topo + i * (bh + gap)
            if i:
                seta(d, W // 2, y - gap + 4, W // 2, y - 4)
            caixa(d, x, y, bw, bh, rot, sub, i == len(caixas) - 1)
    return img


def desenhar_terminal(cfg, cena, linhas, visiveis):
    img, d = base(cena["titulo"], cena["subtitulo"],
                  cfg["titulo_canal"], cfg["episodio"])
    d.rounded_rectangle([135, 248, W - 135, 983], radius=24,
                        fill=(2, 6, 23), outline=BORDA, width=2)
    for i, cor in enumerate([(248, 113, 113), (251, 191, 36), (74, 222, 128)]):
        d.ellipse([180 + i * 51, 282, 210 + i * 51, 312], fill=cor)
    d.text((360, 276), "terminal", font=fonte(FONTE, 33), fill=SUAVE)
    f = fonte(FONTE_M, 26)
    y = 320
    for linha in linhas[:visiveis]:
        cor = DESTAQUE if linha.startswith("$") else ((248, 113, 113) if "ERRO" in linha or "recuperação" in linha and "9" in linha else ((74, 222, 128) if "CORREÇÃO" in linha or "aprovado" in linha else TEXTO))
        d.text((195, y), linha, font=f, fill=cor)
        y += 34
    return img


def desenhar_capa(cfg):
    img = Image.new("RGB", (1280, 720), FUNDO)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1280, 14], fill=AMBAR)
    f = fonte(FONTE_B, 118)
    for i, palavra in enumerate(["SE ISSO,", "ENTÃO", "AQUILO"]):
        d.text((70, 60 + i * 140), palavra, font=f,
               fill=AMBAR if i == 1 else TEXTO)
    # mini diagrama derivado: pergunta -> dois caminhos
    caixa(d, 820, 90, 380, 110, "idade >= 18?", "", True, mono=True)
    seta(d, 1010, 200, 900, 300)
    seta(d, 1010, 200, 1120, 300)
    caixa(d, 760, 304, 280, 100, "pode entrar", "", False)
    caixa(d, 1060, 304, 190, 100, "não pode", "", False)
    d.text((70, 600), "como o programa toma decisões",
           font=fonte(FONTE, 40), fill=SUAVE)
    d.text((70, 655), cfg["titulo_canal"], font=fonte(FONTE_B, 30),
           fill=DESTAQUE)
    return img


def _esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace(chr(34), "&quot;"))


def svg_cena(cfg, cena, visiveis, linhas_terminal=None):
    """SVG fonte 1920x1080 da cena com `visiveis` caixas/linhas."""
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" '
              f'height="1080" viewBox="0 0 1920 1080">',
              '<rect width="1920" height="1080" fill="#0f172a"/>',
              '<rect width="1920" height="15" fill="#2dd4bf"/>',
              f'<text x="96" y="120" font-family="sans-serif" '
              f'font-size="69" font-weight="bold" fill="#f1f5f9">'
              f'{_esc(cena["titulo"])}</text>',
              f'<text x="96" y="185" font-family="sans-serif" '
              f'font-size="42" fill="#94a3b8">{_esc(cena["subtitulo"])}</text>']
    if cena.get("layout") == "terminal" and linhas_terminal is not None:
        partes.append('<rect x="135" y="248" width="1650" height="735" '
                      'rx="24" fill="#020617" stroke="#334155"/>')
        for i, linha in enumerate(linhas_terminal[:visiveis]):
            cor = "#2dd4bf" if linha.startswith("$") else "#f1f5f9"
            partes.append(f'<text x="195" y="{360 + i * 34}" '
                          f'font-family="monospace" font-size="30" '
                          f'fill="{cor}">{_esc(linha)}</text>')
    else:
        caixas = cena["caixas"][:visiveis]
        n = max(len(cena["caixas"]), 1)
        bh = 705 // n - 24
        for i, (rot, sub) in enumerate(caixas):
            y = 255 + i * (bh + 24)
            ativa = i == len(caixas) - 1
            borda = "#2dd4bf" if ativa else "#334155"
            partes.append(f'<rect x="390" y="{y}" width="1140" '
                          f'height="{bh}" rx="27" fill="#1e293b" '
                          f'stroke="{borda}" stroke-width="4"/>')
            partes.append(f'<text x="960" y="{y + bh // 2}" '
                          f'text-anchor="middle" font-family="sans-serif" '
                          f'font-size="48" font-weight="bold" '
                          f'fill="#f1f5f9">{_esc(rot)}</text>')
            if sub:
                partes.append(f'<text x="960" y="{y + bh // 2 + 48}" '
                              f'text-anchor="middle" '
                              f'font-family="sans-serif" font-size="36" '
                              f'fill="#fbbf24">{_esc(sub)}</text>')
    partes.append(f'<text x="96" y="1015" font-family="sans-serif" '
                  f'font-size="33" fill="#94a3b8">'
                  f'{_esc(cfg["titulo_canal"])}  •  '
                  f'{_esc(cfg["episodio"])}</text></svg>')
    return "\n".join(partes) + "\n"


def gerar(cfg, linhas_terminal, saida):
    os.makedirs(saida, exist_ok=True)
    manifesto = {}
    for cena in cfg["cenas"]:
        frames = []
        if cena.get("layout") == "terminal":
            total = len(linhas_terminal)
            for v in range(1, total + 1):
                nome = f"{cena['id']}-{v:02d}.png"
                desenhar_terminal(cfg, cena, linhas_terminal, v).save(
                    os.path.join(saida, nome))
                with open(os.path.join(saida, nome[:-4] + ".svg"), "w",
                          encoding="utf-8") as fsvg:
                    fsvg.write(svg_cena(cfg, cena, v, linhas_terminal))
                frames.append(nome)
        else:
            for v in range(1, len(cena["caixas"]) + 1):
                nome = f"{cena['id']}-{v:02d}.png"
                desenhar_cena(cfg, cena, v).save(os.path.join(saida, nome))
                with open(os.path.join(saida, nome[:-4] + ".svg"), "w",
                          encoding="utf-8") as fsvg:
                    fsvg.write(svg_cena(cfg, cena, v))
                frames.append(nome)
        manifesto[cena["id"]] = frames
    return manifesto


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cenas", required=True)
    ap.add_argument("--saida", default="frames")
    ap.add_argument("--terminal", help="arquivo com linhas reais do terminal")
    ap.add_argument("--capa", help="caminho da capa PNG a gerar")
    args = ap.parse_args()
    with open(args.cenas, encoding="utf-8") as f:
        cfg = json.load(f)
    linhas = []
    if args.terminal:
        with open(args.terminal, encoding="utf-8") as f:
            linhas = [l.rstrip("\n") for l in f if l.strip()]
    manifesto = gerar(cfg, linhas, args.saida)
    if args.capa:
        desenhar_capa(cfg).save(args.capa)
    print(json.dumps(manifesto, ensure_ascii=False))


if __name__ == "__main__":
    main()
