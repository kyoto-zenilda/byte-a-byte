# Skills — Canal Byte a Byte (Série Programação + IA)

Este pacote contém as 5 skills modulares para execução via **subagentes efêmeros** (cada subagente carrega apenas uma skill, grava o manifesto em disco e é encerrado).

## Estrutura
- `01-env-doctor-setup/SKILL.md`: diagnóstico e preparação do ambiente isolado (`<workspace-do-projeto>`).
- `02-svg-zachary-builder/SKILL.md`: geração de diagramas SVG/PNG via template travado.
- `03-terminal-debxp-recorder/SKILL.md`: gravação real de terminal (código-fonte + erro + correção).
- `04-audio-sync-assembler/SKILL.md`: montagem áudio-driven (`ffprobe`) com vozes realistas.
- `05-curadoria-qa-gate/SKILL.md`: auditoria independente com provas visuais e `manifesto_entrega.json`.


## Ajustes obrigatórios Byte a Byte
- Usar caminhos reais do ambiente do muse-zenilda; `<workspace-do-projeto>` substitui qualquer caminho presumido.
- Scripts citados devem existir, ser testados e ter comando/exit code no manifesto; skill sem script executável não prova entrega.
- Equivalentes reais declarados: `cairosvg` se `rsvg-convert` ausente; `asciinema/agg` ou captura nítida provada. Pillow desenhando frame/terminal não é equivalente sem aceite explícito de Lucinei.
- Cobertura mínima 90%; scanner de privacidade exit 0; hashes SHA-256.
- Tokens com fonte/método; estimativa não fecha portão.
- GitHub sem MP4 e sem áudio original com nomes; vídeo só YouTube, publicação de Tamakoshi.
- Subagente efêmero não é delegação aos agentes OpenCode; muse-zenilda é dono, Tamakoshi/Shiryu auditam, aceite final de Lucinei.
