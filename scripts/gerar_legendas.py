#!/usr/bin/env python3
"""Gera .srt a partir do roteiro, sem nomes de falantes.

Sincronia por proporção de caracteres sobre a duração real do áudio
(método declarado; limitação: não é alinhamento forçado — pausas e
ritmos diferentes deslocam cues individuais). Cada fala é quebrada em
cues de até ~80 caracteres, com tempo proporcional dentro da fala.
Uso: gerar_legendas.py --roteiro roteiro.txt --duracao 924.12 --saida ep4.srt
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler_falas, tempos_proporcionais  # noqa: E402

MAX_CUE = 80


def quebrar(texto, limite=MAX_CUE):
    frases = re.split(r"(?<=[.!?])\s+", texto)
    cues, atual = [], ""
    for frase in frases:
        while len(frase) > limite:
            corte = frase.rfind(" ", 0, limite)
            corte = corte if corte > 0 else limite
            if atual:
                cues.append(atual)
                atual = ""
            cues.append(frase[:corte].strip())
            frase = frase[corte:].strip()
        if len(atual) + len(frase) + 1 <= limite:
            atual = f"{atual} {frase}".strip()
        else:
            if atual:
                cues.append(atual)
            atual = frase
    if atual:
        cues.append(atual)
    return cues


def fmt(segundos):
    ms = int(round(segundos * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


NOMES_VOCATIVO = ["Tamakoshi", "Marina"]


def sem_nomes(texto):
    """Nome pessoal zero no artefato: remove vocativos com nome próprio.

    O áudio mantém os nomes (observação no README/ledger); a legenda
    perde só o vocativo, sem mudar o sentido da frase.
    """
    for nome in NOMES_VOCATIVO:
        texto = re.sub(rf",\s*{nome}(?=[.!?])", "", texto)
        texto = re.sub(rf"\b{nome},\s*", "", texto)
    return texto


def gerar_srt(falas, duracao):
    falas = [sem_nomes(f) for f in falas]
    tempos = tempos_proporcionais(falas, duracao)
    blocos, n = [], 0
    for fala, (inicio, fim) in zip(falas, tempos):
        cues = quebrar(fala)
        pesos = [max(len(c), 1) for c in cues]
        total = sum(pesos)
        acumulado = 0
        for cue, peso in zip(cues, pesos):
            ini = inicio + (fim - inicio) * acumulado / total
            acumulado += peso
            fim_cue = inicio + (fim - inicio) * acumulado / total
            n += 1
            blocos.append(f"{n}\n{fmt(ini)} --> {fmt(fim_cue)}\n{cue}\n")
    return "\n".join(blocos)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roteiro", required=True)
    ap.add_argument("--duracao", type=float, required=True)
    ap.add_argument("--saida", required=True)
    args = ap.parse_args()
    srt = gerar_srt(ler_falas(args.roteiro), args.duracao)
    with open(args.saida, "w", encoding="utf-8") as f:
        f.write(srt)
    print(f"cues={srt.count('-->')} arquivo={args.saida}")


if __name__ == "__main__":
    main()
