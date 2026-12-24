#!/usr/bin/env python3
"""Erro proposital do Ep.4: pergunta fraca primeiro rouba o aprovado.

Ordem errada de propósito para o terminal mostrar o erro real:
nota 9 cai em recuperação porque `nota >= 5` é testado antes de
`nota >= 7`. A correção é exercicio_nota.py (mais forte primeiro).
Uso: python3 erro_ordem.py [nota ...]   (sem argumento: 9)
"""
import sys


def resultado_errado(nota):
    if nota >= 5:
        return "recuperação"
    elif nota >= 7:
        return "aprovado"
    else:
        return "reprovado"


def main(argv):
    notas = [float(a) for a in argv] or [9]
    for nota in notas:
        exibida = int(nota) if nota == int(nota) else nota
        print(f"nota {exibida} -> {resultado_errado(nota)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
