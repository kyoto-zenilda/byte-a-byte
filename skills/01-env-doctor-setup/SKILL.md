---
name: env-doctor-setup
description: Diagnostica e prepara o ambiente isolado de produção audiovisual do canal Byte a Byte antes de qualquer episódio.
---

# Skill 01: Diagnóstico e Preparação do Ambiente (Subagente Efêmero)

## Objetivo
Validar e preparar `<workspace-do-projeto>` sem poluir o sistema global (`sudo apt` genérico é PROIBIDO).

## Regras Estritas
1. NÃO gere roteiro, SVG ou áudio. Apenas diagnostique e prepare a infraestrutura.
2. Mantenha todas as dependências Python em `<workspace-do-projeto>/.venv` com versões fixadas em `requirements.txt`.
3. Se faltar ferramenta de sistema (`ffmpeg`, `ffprobe`, `rsvg-convert`, fontes `Inter` e `JetBrains Mono`), registre no relatório de diagnóstico e aguarde aprovação/container em vez de rodar instalação global cega.
4. Garanta a sanitização obrigatória do ambiente de gravação:
   - `USER=demo`
   - `HOSTNAME=lab`
   - `PS1='aluno@byteabyte:~$ '`

## Procedimento
1. Criar/validar árvore:
   `<workspace-do-projeto>/{bin,templates,assets,episodios,skills}`
2. Checar presença e versão de: `python3`, `ffmpeg`, `ffprobe`, `rsvg-convert`, `nl`/`bat`.
3. Validar existência do template base `<workspace-do-projeto>/templates/card_16x9.svg` (1920x1080, fundo `#0F1115`, grid `#232834`, cards `#181C24`, cores `#3776AB`, `#FFC107`, `#43A047`, `#E53935`).
4. Checar se os scripts do motor existem em `<workspace-do-projeto>/bin/`:
   - `render_svg.py`
   - `motor/scripts/terminal_driver.py`
   - `montar_video.py`
   - `episodios/04-se-isso-entao-aquilo-v4/scripts/qa_etapa9.py`

## Saída Obrigatória (Contrato)
Gravar `<workspace-do-projeto>/env_status.json` com:
- `status`: `"pronto"` ou `"bloqueado"`
- `ferramentas`: versão encontrada de cada binário
- `faltantes`: lista do que precisa ser provisionado
- `sanitizado`: `true/false` e `ps1`: `"aluno@byteabyte:~$ "` (fixo, sem placeholder)
- `fontes`: por nome solicitado (Inter, JetBrains Mono, DejaVu Sans, monospace): `efetiva`, `arquivo`, `fallback` bool — fonte efetiva declarada, troca silenciosa proibida; `fonte_efetiva_svg` = fonte do template
- `ferramentas`: por binário crítico (agg, ffmpeg, ffprobe, rsvg-convert, python3, nl, bat): `presente`, `caminho`, `versao` e `sha256`; ausente declarado (ex.: rsvg-convert ausente → equivalente cairosvg declarado)
- Script: `motor/scripts/env_doctor.py` gera `env_status.json`
Encerre o subagente imediatamente após gravar o JSON.


## Ajustes obrigatórios Byte a Byte
- Usar caminhos reais do ambiente do muse-zenilda; `<workspace-do-projeto>` substitui qualquer caminho presumido.
- Scripts citados devem existir, ser testados e ter comando/exit code no manifesto; skill sem script executável não prova entrega.
- Equivalentes reais declarados: `cairosvg` se `rsvg-convert` ausente; `asciinema/agg` ou captura nítida provada. Pillow desenhando frame/terminal não é equivalente sem aceite explícito de Lucinei.
- Cobertura mínima 90%; scanner de privacidade exit 0; hashes SHA-256.
- Tokens com fonte/método; estimativa não fecha portão.
- GitHub sem MP4 e sem áudio original com nomes; vídeo só YouTube, publicação de Tamakoshi.
- Subagente efêmero não é delegação aos agentes OpenCode; muse-zenilda é dono, Tamakoshi/Shiryu auditam, aceite final de Lucinei.
