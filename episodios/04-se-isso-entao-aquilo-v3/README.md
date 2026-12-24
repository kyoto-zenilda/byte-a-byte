# Semana 0 — Ep.4 v3 (Byte a Byte • Programação + IA)

“Se isso, então aquilo: como o programa toma decisões” — prova da
Semana 0 refeita no formato v3, confirmado pela dona do canal em
2026-12-23 21:34 -03.

**Versão anterior reprovada:** `../semana0-ep4/` (1280x720,
“Programação + IA”) foi reprovada pela dona do canal e deve ser refeita neste
formato; mantida sem apagar, não usar para publicação.

## Artefatos

- `ep4-v3.mp4` — 1920x1080, h264 crf18 preset medium, aac 192k
  48kHz, duração do áudio original (924,12s), loudness −14 LUFS
  medido (loudnorm 2 passagens + correção medida).
- `ep4-v3.srt` — legendas sem nomes de falantes.
- `capa.png` — 1280x720, “SE ISSO, ENTÃO AQUILO”, Byte a Byte.
- `frames/` — PNGs 1920x1080 progressivos (caixas surgindo uma a
  uma; nunca o diagrama final no segundo 0) + SVGs fonte 1920x1080
  de cada estado.
- `terminal.txt` — terminal real com ERRO e CORREÇÃO executados:
  `erro_ordem.py 9` → recuperação (pergunta fraca primeiro), depois
  `exercicio_nota.py 9 6 3 7` → aprovado/recuperação/reprovado/
  aprovado. Prompt sanitizado, saída real capturada.
- `exercicio_nota.py`, `erro_ordem.py` — exercício e erro proposital.
- `manifesto.json` / `ledger.json` — arquivos, hashes sha256, checks
  com exit codes, cobertura de testes, tokens com fonte/método,
  loudness, ffprobe, retrabalho registrado.
- `provas/` — frames extraídos do MP4 (abertura/meio/terminal/fim).
- `scripts/` — pipeline determinístico (stdlib + cairosvg+asciinema+agg+ffmpeg (sem Pillow em frames/terminal; capa herdada v2 declarada)).

## Reproduzir

```bash
cd semana0-ep4-v3
python3 -m unittest discover -s tests
python3 scripts/renderizar.py \
  --audio ../episodios/04-se-isso-entao-aquilo-como-o-programa-toma-decisoes/audio-editado.mp3 \
  --roteiro ../episodios/04-se-isso-entao-aquilo-como-o-programa-toma-decisoes/roteiro-editado-sem-nome.txt \
  --base . --preset medium
python3 scripts/validar.py --base . --tempo-producao-s <N> --preset medium
```

Vozes: áudio original mantido, sem edge-tts. Nome pessoal zero nos
artefatos novos (scanner `sanitizar.py` exit 0 + grep de nomes);
as vozes do áudio original se apresentam com nomes próprios —
observação registrada, áudio não alterado.

## Sincronia

Método: proporção de caracteres das falas sobre a duração real do
áudio; cenas por linhas do roteiro. Prova: cues monotônicos, último
fim igual à duração, marcos conferidos nos frames de prova.
Limitação: sem alinhamento forçado — dessincronia fina >0,5s não
provada; auditoria precisa ouvir.

## Lacunas / portões

- Tokens estimados com método declarado (sem contador da
  plataforma); portão 2 (token real medido) segue aberto.
- Retrabalho v3 registrado no ledger após a reprovação da v1.
- Portões 3 (repo+backup), 4 (tempo de postagem) e 5 (decisões)
  fora do produtor. Curadoria não pontuada por quem produziu.
- Nada publicado; auditoria Tamakoshi/Shiryu e aceite da dona do canal
  antes de qualquer publicação (YouTube e GitHub sem MP4/áudio).
