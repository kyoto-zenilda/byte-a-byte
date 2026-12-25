---
name: svg-zachary-builder
description: Renderiza diagramas SVG progressivos (padrão Zachary Huang) a partir de diagramas.json usando template travado e validação automática.
---

# Skill 02: Construtor de Diagramas SVG (Subagente Efêmero)

## Objetivo
Gerar os frames SVG e PNG de cada etapa de um episódio sem escrever XML de SVG à mão via LLM.

## Regras Estritas
1. **PROIBIDO** gerar XML de SVG diretamente no texto. Gere/edite apenas `diagramas.json` e execute `<workspace-do-projeto>/motor/scripts/render_svg.py`.
2. Paleta obrigatória (trava `exit 1` se ausente):
   - Fundo: `#0F1115` | Grid: `#232834` | Card: `#181C24`
   - Fluxo/Conceito: `#3776AB`
   - Condição/Fronteira: `#FFC107`
   - Verdadeiro/Acerto: `#43A047`
   - Falso/Erro: `#E53935`
3. **Máximo de caixas:** até 6 no episódio longo, até 3 no Short.
4. **Crescimento progressivo:** nunca exibir o diagrama final pronto no frame 0; gere `etapa_01.png`, `etapa_02.png`, etc., usando `opacity="0.35"` + linha tracejada para caminhos inativos.
5. **Margem de segurança:** todo conteúdo entre `x=120` e `x=1800` (viewBox `0 0 1920 1080`). Zero corte de texto.

## Schema formal de `diagramas.json`
```json
{"<cena_id>": {"titulo": "str, max_chars 48", "subtitulo": "str, max_chars 64",
  "cards": [{"titulo": "str, max_chars 28", "texto": "str, max_chars 34",
             "cor": "#3776AB|#FFC107|#43A047|#E53935"}]}}
```
- `cards`: lista de 1..6 (longo) / até 3 (Short). Tipos errados, campo ausente ou `max_chars` excedido → `exit 1`.
- **Medição real de largura:** antes de renderizar, `render_svg.py` mede cada texto com as advance widths do TTF da fonte efetiva declarada em `env_status.json` (`fonte_efetiva_svg`); largura > limite do card (820-2*40=740px; título/subtítulo 1680px) → `exit 1`, além da margem x=120..1800. Medidas gravadas em `cenas/medidas_texto.json`.

## Procedimento
1. Validar o schema de `<workspace-do-projeto>/episodios/<id>/diagramas.json`.
2. Executar:
   ```bash
   <workspace-do-projeto>/.venv/bin/python <workspace-do-projeto>/motor/scripts/render_svg.py <workspace-do-projeto>/episodios/<id>/diagramas.json
   ```
3. Converter cada SVG validado para PNG 1920x1080 via `rsvg-convert`.

## Saída Obrigatória (Contrato)
Gravar em `<workspace-do-projeto>/episodios/<id>/svg_manifest.json`:
- lista de arquivos `.svg` e `.png` gerados
- `max_caixas_encontradas`
- `paleta_validada`: `true/false`
- `hashes_sha256`
Encerre o subagente após gravar o manifesto.


## Ajustes obrigatórios Byte a Byte
- Usar caminhos reais do ambiente do muse-zenilda; `<workspace-do-projeto>` substitui qualquer caminho presumido.
- Scripts citados devem existir, ser testados e ter comando/exit code no manifesto; skill sem script executável não prova entrega.
- Equivalentes reais declarados: `cairosvg` se `rsvg-convert` ausente; `asciinema/agg` ou captura nítida provada. Pillow desenhando frame/terminal não é equivalente sem aceite explícito de Lucinei.
- Cobertura mínima 90%; scanner de privacidade exit 0; hashes SHA-256.
- Tokens com fonte/método; estimativa não fecha portão.
- GitHub sem MP4 e sem áudio original com nomes; vídeo só YouTube, publicação de Tamakoshi.
- Subagente efêmero não é delegação aos agentes OpenCode; muse-zenilda é dono, Tamakoshi/Shiryu auditam, aceite final de Lucinei.
