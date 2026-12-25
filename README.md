# Byte a Byte — Programação + IA

Roteiros, cenas, scripts, skills e exercícios da série (sem vídeo/áudio).

## Estado

Semana 0, Ep.4 "Se isso, então aquilo: como o programa toma decisões"
**v4** em `episodios/04-se-isso-entao-aquilo-v4/`: 1920x1080, áudio por
cena travado por ffprobe (delta máx. 0,012s), -14,1 LUFS, 228 legendas.
Auditoria Tamakoshi aprovada com ressalvas; auditoria Shiryu e aceite
final da dona pendentes. Vídeo não publicado.

## Motor e skills

Pipeline determinístico em `motor/` (scripts, template travado
1920x1080, testes) e as 5 skills em `skills/`, com referências aos
scripts reais:

| Skill | Script real | SHA-256 |
|---|---|---|
| 01-env-doctor-setup | `motor/scripts/env_doctor.py` | `4a35c3b158c5c1857bde3929131f2b2db63a7db14b20960313a66a7fff1a8e2d` |
| 02-svg-zachary-builder | `motor/scripts/render_svg.py` | `347ab088a48b8fc6e78d10ac9ddadf9d9d4084e58bd6c256c4b9cb61cacb624d` |
| 03-terminal-debxp-recorder | `motor/scripts/terminal_driver.py` | `433e123301bf0858ad82de00b6647b98e9b295cb9f4357f0cd16266b0aae4135` |
| 04-audio-sync-assembler | `motor/scripts/montar_video.py + motor/scripts/build_audio.py` | `d69f63c39101a59140f5ffe4de9725b414d869798ee6b51fe9e03c5ef6063729` |
| 05-curadoria-qa-gate | `episodios/04-se-isso-entao-aquilo-v4/scripts/qa_etapa9.py` | `ed77a74a637afa4fb0255a372f2c9686af3be4836462e8055dda15be00f89dc9` |

Template: `motor/templates/card_16x9.svg` (`8ad4717f5f228a2584cc73bb03a000d32f9902e86efee1a14bf24f588cf82121`).
Testes do motor: `motor/tests/test_motor.py`.

```bash
python3 -m unittest discover -s motor/tests -v
```

## Regras

Ferramentas reais (sem frame/terminal desenhado), código numerado antes
da execução, erro e correção reais, loudnorm uma vez no final,
manifesto com hashes/comandos/exit codes. Sem MP4 nem áudio original
neste repo.
