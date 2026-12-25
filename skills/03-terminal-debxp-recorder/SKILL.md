---
name: terminal-debxp-recorder
description: Grava takes reais de terminal (padrão debxp) exibindo código-fonte, erro real e correção real, sem simulação e sem degradação por GIF.
---

# Skill 03: Gravador de Terminal Real (Subagente Efêmero)

## Objetivo
Produzir takes nítidos em vídeo (`take_erro.mp4` e `take_ok.mp4`) com execução real dentro de `<workspace-do-projeto>`.

## Regras Estritas
1. **PROIBIDO** simular terminal em HTML/SVG ou inventar saídas de comando.
2. **Sanitização:** nunca exibir `/home/`, `/Users/`, nome pessoal, e-mail ou tokens. Prompt obrigatório fixo: `aluno@byteabyte:~$`.
3. **Legibilidade:** fonte monospace `>= 20pt` aparente em 1920x1080.
4. **`asciinema + agg` autorizado por critério mensurável** (não proibido): vale desde que fonte aparente `>= 20pt` em 1920x1080, frame de prova legível reduzido a 720p (legibilidade celular) e sincronia da cena OK (delta <= 0,05s). Sem cumprir os três, reprova.
5. **Fluxo didático obrigatório (mostrar o código ANTES de rodar):**
   - **Take 1 (Erro):** exibir código com numeração (`nl -ba erro.py` ou `bat`), pausar para leitura, executar `python3 erro.py ...` mostrando o erro real.
   - **Take 2 (Correção):** exibir código corrigido (`nl -ba correto.py` ou `diff -u erro.py correto.py`), pausar para leitura, executar `python3 correto.py ...` mostrando a saída real correta.

## Procedimento
1. Rodar `python3 erro.py` (confirmar falha esperada) e `python3 correto.py` (confirmar sucesso esperado).
2. Executar `<workspace-do-projeto>/motor/scripts/terminal_driver.py <workspace-do-projeto>/episodios/<id>`.
3. Extrair frames de prova: `frame_codigo.png`, `frame_erro.png`, `frame_ok.png`.

## Saída Obrigatória (Contrato)
Gravar `<workspace-do-projeto>/episodios/<id>/terminal_manifest.json` com:
- caminhos e durações de `take_erro.mp4` e `take_ok.mp4`
- código de saída (`returncode`) real de `erro.py` e `correto.py`
- `privacidade_ok`: `true/false` (varredura regex limpa)
Encerre o subagente após gravar o manifesto.


## Ajustes obrigatórios Byte a Byte
- Usar caminhos reais do ambiente do muse-zenilda; `<workspace-do-projeto>` substitui qualquer caminho presumido.
- Scripts citados devem existir, ser testados e ter comando/exit code no manifesto; skill sem script executável não prova entrega.
- Equivalentes reais declarados: `cairosvg` se `rsvg-convert` ausente; `asciinema/agg` ou captura nítida provada. Pillow desenhando frame/terminal não é equivalente sem aceite explícito de Lucinei.
- Cobertura mínima 90%; scanner de privacidade exit 0; hashes SHA-256.
- Tokens com fonte/método; estimativa não fecha portão.
- GitHub sem MP4 e sem áudio original com nomes; vídeo só YouTube, publicação de Tamakoshi.
- Subagente efêmero não é delegação aos agentes OpenCode; muse-zenilda é dono, Tamakoshi/Shiryu auditam, aceite final de Lucinei.
