#!/usr/bin/env python3
"""Preenche template travado com diagramas.json; valida paleta/viewBox/área segura."""
import json, pathlib, re, sys
from pathlib import Path
from xml.sax.saxutils import escape

PALETA = ["#0F1115", "#232834", "#181C24", "#3776AB", "#FFC107", "#43A047", "#E53935"]
RAIZ = Path(__file__).resolve().parent.parent

MAX_CHARS = {"titulo": 48, "subtitulo": 64, "card_titulo": 28, "card_texto": 34}
SEMANTICAS = PALETA[3:]
CARD_W, CARD_PAD = 820, 40
import struct
class FonteTTF:
    """Medicao real: advance widths (cmap fmt4 + hmtx) do TTF, stdlib."""
    def __init__(self, caminho):
        self.d = pathlib.Path(caminho).read_bytes()
        num = struct.unpack_from(">H", self.d, 4)[0]
        self.tab = {}
        for i in range(num):
            off = 12 + i*16
            self.tab[self.d[off:off+4].decode("latin1")] = struct.unpack_from(">II", self.d, off+8)
        self.upem = struct.unpack_from(">H", self.d, self.tab["head"][0]+18)[0]
        self.num_h = struct.unpack_from(">H", self.d, self.tab["hhea"][0]+34)[0]
        off = self.tab["cmap"][0]; n = struct.unpack_from(">H", self.d, off+2)[0]; self.sub=None
        for i in range(n):
            plat, enc, so = struct.unpack_from(">HHI", self.d, off+4+i*8)
            if struct.unpack_from(">H", self.d, off+so)[0] == 4 and plat in (0,3):
                self.sub = off+so; break
        seg2 = struct.unpack_from(">H", self.d, self.sub+6)[0]; self.seg = seg2//2
        b = self.sub+14
        self.end=[struct.unpack_from(">H",self.d,b+2*i)[0] for i in range(self.seg)]; b+=seg2+2
        self.start=[struct.unpack_from(">H",self.d,b+2*i)[0] for i in range(self.seg)]; b+=seg2
        self.delta=[struct.unpack_from(">h",self.d,b+2*i)[0] for i in range(self.seg)]
        self.ro_off=b+seg2
        self.ro=[struct.unpack_from(">H",self.d,self.ro_off+2*i)[0] for i in range(self.seg)]
    def glifo(self, cp):
        for i in range(self.seg):
            if self.start[i] <= cp <= self.end[i]:
                if self.ro[i]==0: return (cp+self.delta[i])%65536
                pos=self.ro_off+2*i+self.ro[i]+2*(cp-self.start[i])
                gid=struct.unpack_from(">H",self.d,pos)[0]
                return (gid+self.delta[i])%65536 if gid else 0
        return 0
    def largura(self, texto, tamanho):
        hmtx=self.tab["hmtx"][0]; total=0
        for ch in texto:
            gid=min(self.glifo(ord(ch)), self.num_h-1)
            total+=struct.unpack_from(">H",self.d,hmtx+gid*4)[0]
        return total/self.upem*tamanho

def fonte_efetiva():
    arq = RAIZ/"env_status.json"
    if arq.exists():
        f = json.loads(arq.read_text()).get("fonte_efetiva_svg") or {}
        if f.get("arquivo") and pathlib.Path(f["arquivo"]).exists():
            return f["arquivo"], f.get("efetiva")
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVu Sans (fallback declarado)"

def validar_schema(dados):
    erros=[]
    for campo in ("titulo","subtitulo"):
        v=dados.get(campo)
        if not isinstance(v,str) or not v: erros.append(f"{campo}: str obrigatoria")
        elif len(v)>MAX_CHARS[campo]: erros.append(f"{campo}: {len(v)} > max_chars {MAX_CHARS[campo]}")
    cards=dados.get("cards")
    if not isinstance(cards,list) or not 1<=len(cards)<=6:
        return erros+["cards: lista de 1..6 obrigatoria"]
    for i,c in enumerate(cards):
        for campo,chave in (("titulo","card_titulo"),("texto","card_texto")):
            v=c.get(campo)
            if not isinstance(v,str) or not v: erros.append(f"cards[{i}].{campo}: str obrigatoria")
            elif len(v)>MAX_CHARS[chave]: erros.append(f"cards[{i}].{campo}: {len(v)} > max_chars {MAX_CHARS[chave]}")
        if c.get("cor") not in SEMANTICAS: erros.append(f"cards[{i}].cor fora da paleta semantica")
    return erros

def validar_larguras(dados, fonte=None):
    fonte = fonte or FonteTTF(fonte_efetiva()[0])
    testes=[("titulo",dados["titulo"],72,1680),("subtitulo",dados["subtitulo"],40,1680)]
    for i,c in enumerate(dados["cards"]):
        testes += [(f"cards[{i}].titulo",c["titulo"],46,CARD_W-2*CARD_PAD),
                   (f"cards[{i}].texto",c["texto"],38,CARD_W-2*CARD_PAD)]
    erros,medidas=[],[]
    medidas={}
    for nome,texto,tam,limite in testes:
        larg=fonte.largura(texto,tam)
        medidas[nome]={"largura_px":round(larg,1),"limite_px":limite}
        if larg>limite: erros.append(f"{nome}: largura {larg:.0f}px > limite {limite}px (estouro no card)")
    return erros,medidas

def validar(svg):
    erros = []
    if 'viewBox="0 0 1920 1080"' not in svg:
        erros.append("viewBox != 0 0 1920 1080")
    for cor in PALETA:
        if cor not in svg:
            erros.append(f"cor da paleta ausente: {cor}")
    for x in re.findall(r'<text x="(\d+)"', svg):
        if not 120 <= int(x) <= 1800:
            erros.append(f"texto fora da área segura x={x}")
    return erros

def montar(dados):
    tpl = (RAIZ / "templates/card_16x9.svg").read_text()
    cards = []
    for i, c in enumerate(dados["cards"]):
        x = 120 + (i % 2) * 860
        y = 300 + (i // 2) * 300
        cards.append(
            f'<rect x="{x}" y="{y}" width="820" height="240" rx="24" fill="#181C24" '
            f'stroke="{c["cor"]}" stroke-width="6"/>'
            f'<text x="{x+40}" y="{y+100}" font-family="DejaVu Sans" font-size="46" '
            f'font-weight="bold" fill="{c["cor"]}">{escape(c["titulo"])}</text>'
            f'<text x="{x+40}" y="{y+170}" font-family="DejaVu Sans" font-size="38" '
            f'fill="#FFFFFF">{escape(c["texto"])}</text>')
    return (tpl.replace("{{TITULO}}", escape(dados["titulo"]))
               .replace("{{SUBTITULO}}", escape(dados["subtitulo"]))
               .replace("{{CARDS}}", "\n".join(cards)))

def main():
    dados = json.loads((RAIZ / "diagramas.json").read_text())["cena_01"]
    erros = validar_schema(dados); medidas = {}
    if not erros:
        e2, medidas = validar_larguras(dados); erros += e2
    svg = montar(dados) if not erros else ""
    if svg: erros += validar(svg)
    if erros:
        print("ERRO render_svg:", "; ".join(erros), file=sys.stderr); return 1
    (RAIZ / "cenas/cena_01.svg").write_text(svg)
    (RAIZ / "cenas/medidas_texto.json").write_text(json.dumps(medidas, indent=2))
    import cairosvg
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(RAIZ / "frame_svg.png"),
                     output_width=1920, output_height=1080)
    print("frame_svg.png OK schema/max_chars/largura-real/paleta/viewBox/area segura")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
