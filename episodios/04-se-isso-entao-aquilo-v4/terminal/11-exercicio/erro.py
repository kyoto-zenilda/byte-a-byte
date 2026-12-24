import sys

def resultado(nota):
    if nota >= 5:          # pergunta fraca primeiro: ERRO
        return "recuperação"
    elif nota >= 7:
        return "aprovado"
    else:
        return "reprovado"

for nota in [float(a) for a in sys.argv[1:]] or [9]:
    print(f"nota {int(nota)} -> {resultado(nota)}")
