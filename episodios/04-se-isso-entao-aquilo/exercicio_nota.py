#!/usr/bin/env python3
"""Exercício do Ep.4: aprovado / recuperação / reprovado.

Regras do episódio: aprovado a partir de 7, recuperação a partir de 5,
reprovado abaixo de 5. A ordem importa: pergunta mais forte primeiro.
Uso: python3 exercicio_nota.py [nota ...]   (sem argumento: 9 6 3 7)
"""
import sys


def resultado(nota):
    if nota >= 7:
        return "aprovado"
    elif nota >= 5:
        return "recuperação"
    else:
        return "reprovado"


def main(argv):
    notas = [float(a) for a in argv] or [9, 6, 3, 7]
    for nota in notas:
        exibida = int(nota) if nota == int(nota) else nota
        print(f"nota {exibida} -> {resultado(nota)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
