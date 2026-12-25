---
name: curadoria-qa-gate
description: Auditoria final independente (QA Gate) do episódio pronto com provas executáveis, scanner de privacidade e manifesto_entrega.json.
---

# Skill 05: Curadoria Final e QA Gate (Subagente Efêmero)

## Objetivo
Auditar friamente o vídeo final do canal **Byte a Byte** (série *Programação + IA*) com **contexto limpo**, sem confiar em promessas dos subagentes produtores.

## Regras de Falha Crítica (DESCARTADO automático, nota máx 6/12)
1. Nome pessoal, `/home/`, `/Users/`, e-mail ou token visível/falado.
2. Terminal simulado, saída inventada ou ausência do código-fonte antes da execução.
3. Diagrama final completo já no primeiro frame (`00:00`).
4. Texto cortado nas bordas do SVG ou paleta oficial ausente.
5. Dessincronia áudio x vídeo maior que `0.5s` em qualquer cena.

## Rubrica 0-12 (6 critérios x 0-2) e régua única
| # | Critério | 2 | 1 | 0 |
|---|---|---|---|---|
| 1 | Sincronia áudio x vídeo | delta <=0,05s/cena | <=0,5s | >0,5s |
| 2 | Diagrama/paleta | template+paleta+margem OK | ressalva menor | fora da paleta/corte |
| 3 | Código antes da execução | código+erro+correção reais | parcial | ausente/simulado |
| 4 | Legibilidade | 720p/celular legível | só 1080p | ilegível |
| 5 | Áudio/legendas | -14 LUFS final, srt offset acumulado | ressalva | clipping/dessincronia |
| 6 | Manifesto/privacidade | completo, scanner exit 0 | lacuna declarada | nome pessoal/sem manifesto |
- **Régua única: 8-12 aprova, 7 ajuste, <=6 descarta.** Falha crítica limita a nota a no máximo 6/12.
- **Tokens:** `medicao_tokens: {valor, fonte, metodo, tipo: medido|estimado}`; sem contador real acessível, `tipo: estimado` explícito — estimativa nunca apresentada como métrica exata nem fecha portão.

## Procedimento
1. Executar scanner regex de privacidade em `roteiro.json`, `.srt`, `.py`, `.svg` e transcrição.
2. Extrair frames de prova obrigatórios via `ffmpeg` para `<workspace-do-projeto>/episodios/<id>/provas/`:
   - `frame_00s.png` (gancho)
   - `frame_svg_max.png` (diagrama com mais caixas)
   - `frame_codigo.png` (código-fonte visível no terminal)
   - `frame_erro.png` (erro real)
   - `frame_ok.png` (correção real)
   - `frame_final.png` (chamada GitHub)
3. Conferir `env_status.json`, `svg_manifest.json`, `terminal_manifest.json` e `assembly_manifest.json` (hashes SHA-256 + testes + cobertura).
4. Medir tokens consumidos no fluxo de conteúdo vs. execução determinística local.

## Saída Obrigatória (Contrato)
Gravar `<workspace-do-projeto>/episodios/<id>/manifesto_entrega.json` com:
- `status`: `"aprovado" | "em_ajuste" | "descartado"`
- `nota_curadoria`: `0-12`
- `falha_critica`: `true/false` + motivo + timestamp
- `provas_visuais`: lista dos PNGs extraídos
- `scanner_privacidade`: `"limpo"` ou lista de ocorrências
- `hashes_sha256` e `medicao_tokens`
- `pendencias`: lista objetiva (máx. 5 itens)
Pronto para auditoria Tamakoshi/Shiryu e aceite final do dono do canal.


## Ajustes obrigatórios Byte a Byte
- Usar caminhos reais do ambiente do muse-zenilda; `<workspace-do-projeto>` substitui qualquer caminho presumido.
- Scripts citados devem existir, ser testados e ter comando/exit code no manifesto; skill sem script executável não prova entrega.
- Equivalentes reais declarados: `cairosvg` se `rsvg-convert` ausente; `asciinema/agg` ou captura nítida provada. Pillow desenhando frame/terminal não é equivalente sem aceite explícito de Lucinei.
- Cobertura mínima 90%; scanner de privacidade exit 0; hashes SHA-256.
- Tokens com fonte/método; estimativa não fecha portão.
- GitHub sem MP4 e sem áudio original com nomes; vídeo só YouTube, publicação de Tamakoshi.
- Subagente efêmero não é delegação aos agentes OpenCode; muse-zenilda é dono, Tamakoshi/Shiryu auditam, aceite final de Lucinei.
