---
name: audio-sync-assembler
description: Monta o episódio final com sincronia matemática Áudio-Driven (1 áudio por cena via ffprobe), mantendo o motor de vozes realista atual.
---

# Skill 04: Montagem e Sincronia Áudio x Vídeo (Subagente Efêmero)

## Objetivo
Eliminar qualquer dessincronia travando a duração de cada cena visual exatamente na duração real do seu arquivo de áudio.

## Regras Estritas
1. **Motor de voz:** MANTENHA o motor de vozes realista já configurado no projeto. Não substitua por TTS inferior sem teste A/B aprovado.
2. **PROIBIDO** gerar um único áudio longo e estimar tempos de corte.
3. **Audio-Driven Timing obrigatório:**
   - Gerar `cenas/cena_XX.wav` individual para cada bloco do `roteiro.json`.
   - Ler a duração exata de cada `.wav` com `ffprobe`.
   - Gerar `cenas/cena_XX.mp4` com exatamente a duração daquele `.wav`.
   - Concatenar apenas clipes já sincronizados.
4. **Normalização só no final:** PROIBIDO `loudnorm` por cena (salto de volume entre cenas). Por cena trava-se só a duração real via `ffprobe`; `loudnorm=I=-14:TP=-1.5:LRA=11` roda **uma única vez** no episódio final concatenado.
5. **Rota dupla de áudio:** Rota A (novo episódio) = `cena_XX.wav` nativo gerado por cena; Rota B (já gravado, ex. Ep.4) = corte do áudio master pelos timestamps do `.srt` de origem (`parse_srt`). Rota usada declarada no manifesto.
6. **Legendas por offset acumulado:** timestamp final = soma das durações reais (ffprobe) das cenas anteriores + offset relativo do cue na cena. Nunca estimativa.
7. **Idempotência/cache:** SHA-256 dos inputs por cena em `cenas/cache.json`; cena inalterada = cache hit, não re-renderiza.
8. Gerar legendas (`.srt` ao lado, não queimadas) `.srt` sincronizadas com termos técnicos corretos (`if`, `elif`, `else`, `indentação`).

## Procedimento
1. Executar `<workspace-do-projeto>/.venv/bin/python <workspace-do-projeto>/motor/scripts/montar_video.py <workspace-do-projeto>/episodios/<id>`.
2. Verificar por `ffprobe` se `abs(duracao_video - duracao_audio) <= 0.05s` em **todas** as cenas.

## Saída Obrigatória (Contrato)
Gravar `<workspace-do-projeto>/episodios/<id>/assembly_manifest.json` com:
- tabela `cena -> duracao_audio -> duracao_video -> delta`
- caminho e SHA-256 do `.mp4` final e do `.srt`
Encerre o subagente após gravar o manifesto.


## Ajustes obrigatórios Byte a Byte
- Usar caminhos reais do ambiente do muse-zenilda; `<workspace-do-projeto>` substitui qualquer caminho presumido.
- Scripts citados devem existir, ser testados e ter comando/exit code no manifesto; skill sem script executável não prova entrega.
- Equivalentes reais declarados: `cairosvg` se `rsvg-convert` ausente; `asciinema/agg` ou captura nítida provada. Pillow desenhando frame/terminal não é equivalente sem aceite explícito de Lucinei.
- Cobertura mínima 90%; scanner de privacidade exit 0; hashes SHA-256.
- Tokens com fonte/método; estimativa não fecha portão.
- GitHub sem MP4 e sem áudio original com nomes; vídeo só YouTube, publicação de Tamakoshi.
- Subagente efêmero não é delegação aos agentes OpenCode; muse-zenilda é dono, Tamakoshi/Shiryu auditam, aceite final de Lucinei.
