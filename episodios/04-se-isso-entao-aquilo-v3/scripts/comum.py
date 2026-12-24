"""Utilidades compartilhadas do pipeline Semana 0 (stdlib apenas)."""
import re

FALA = re.compile(r"^[^:]{1,30}:\s*(.*)$")


def ler_falas(caminho):
    """Lê o roteiro 'Nome: texto' e devolve só os textos, sem nomes."""
    falas = []
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha:
                continue
            m = FALA.match(linha)
            falas.append(m.group(1).strip() if m else linha)
    return falas


def tempos_proporcionais(falas, duracao_s):
    """Tempos (inicio, fim) por fala, proporcionais ao nº de caracteres.

    Método declarado: assume velocidade de fala constante sobre a duração
    real do áudio. Limitação: pausas e ritmos diferentes deslocam cues
    individuais; não é alinhamento forçado.
    """
    pesos = [max(len(f), 1) for f in falas]
    total = sum(pesos)
    tempos, acumulado = [], 0
    for peso in pesos:
        inicio = duracao_s * acumulado / total
        acumulado += peso
        tempos.append((inicio, duracao_s * acumulado / total))
    return tempos


def tempo_cena(cena, tempos):
    ini_linha, fim_linha = cena["linhas"]
    return tempos[ini_linha - 1][0], tempos[fim_linha - 1][1]
