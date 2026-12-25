import sys

def resultado(nota):
    if nota >= 7:          # pergunta forte primeiro: CORRETO
        return "aprovado"
    elif nota >= 5:
        return "recuperação"
    else:
        return "reprovado"

for nota in [float(a) for a in sys.argv[1:]] or [9, 6, 3, 7]:
    print(f"nota {int(nota)} -> {resultado(nota)}")
