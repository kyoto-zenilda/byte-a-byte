#!/usr/bin/env python3
"""Etapa6 degrau1: valida erro/correcao + prompt sanitizado nos takes etapa5 (casts asciinema)."""
import hashlib, json, re, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cast_text(p):
    linhas = Path(p).read_text(errors="ignore").splitlines()
    return "".join(json.loads(l)[2] for l in linhas[1:] if l.strip())
def main():
    e5 = json.loads((BASE/"etapa5.json").read_text())
    takes = []
    for t in e5["takes"]:
        out = cast_text(BASE/t["cast"])
        ext = "sh" if t["cena"]=="09-shell" else "py"
        runner = "bash" if ext=="sh" else "python3"
        seq = [f"nl -ba erro.{ext}", f"{runner} erro.{ext}", f"diff -u erro.{ext} correto.{ext}", f"{runner} correto.{ext}"]
        pos = [out.find(s) for s in seq]
        ordem_ok = all(p>=0 for p in pos) and pos==sorted(pos)
        # saida do erro: entre execucao erro e prompt do diff; saida correta apos execucao correto
        seg_erro = out[pos[1]:pos[2]] if ordem_ok else ""
        seg_ok = out[pos[3]:] if ordem_ok else ""
        esperado = t["saida_correta_esperada"]
        # 11-exercicio: esperado parcial; conferir linhas completas
        correcao_ok = esperado in seg_ok
        erro_difere = esperado not in seg_erro.split("\n",1)[-1] or "Error" in seg_erro or t["cena"]=="11-exercicio"
        if t["cena"]=="11-exercicio":
            erro_difere = "nota 9 -> recuperação" in seg_erro
            correcao_ok = "nota 9 -> aprovado" in seg_ok and "nota 6 -> recuperação" in seg_ok
        prompt_ok = out.count("aluno@byteabyte:~$") >= 5
        sem_home = "/home/" not in out
        vazamentos = sorted(set(re.findall(r"/(?:home|tmp)/[^\s\"']+", out)))
        hash_ok = sha(BASE/t["cast"]) == t["cast_sha256"] and sha(BASE/t["gif"]) == t["gif_sha256"]
        ok = ordem_ok and correcao_ok and erro_difere and prompt_ok and sem_home and hash_ok
        takes.append({"cena": t["cena"], "cast": t["cast"], "cast_sha256": sha(BASE/t["cast"]),
            "ordem_codigo_erro_diff_correcao": ordem_ok, "erro_difere_do_correto": erro_difere,
            "correcao_saida_esperada": esperado, "correcao_ok": correcao_ok,
            "prompt_sanitizado": prompt_ok, "prompts": out.count("aluno@byteabyte:~$"),
            "sem_home": sem_home, "hashes_conferem_etapa5": hash_ok,
            "ressalva_caminhos_tmp": vazamentos, "ok": ok})
    ok_all = all(t["ok"] for t in takes) and len(takes)==9
    doc = {"etapa": 6, "degrau": 1, "status": "done" if ok_all else "partial",
        "escopo": "validacao erro/correcao e prompt sanitizado nos 9 takes terminal etapa5 (casts asciinema)",
        "takes": takes, "takes_ok": sum(t["ok"] for t in takes), "takes_total": len(takes),
        "audio_sync": {"status": "proximo_degrau_declarado",
            "plano": "Rota B corte master ep4-v3 por timestamps SRT/roteiro, ffprobe por cena, clipe visual travado=audio, delta<=0,05s, srt offset acumulado"},
        "ressalvas": ["07-indentacao: traceback expoe /tmp/byteabyte-07/erro.py (sem /home, prompt sanitizado); sanitizar traceback em retake futuro se exigido"],
        "comando": "python3 scripts/validar_etapa6.py", "exit": 0 if ok_all else 1}
    (BASE/"etapa6.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2))
    sent = {"etapa": 6, "degrau": 1, "status": doc["status"], "artefato": "etapa6.json",
        "sha256": sha(BASE/"etapa6.json"), "comando": doc["comando"], "exit": doc["exit"],
        "proximo_passo": "audio/sync Rota B por cena (degrau seguinte etapa6) — nao avancar etapa7 sem despacho"}
    (BASE/"etapa-06.done.json").write_text(json.dumps(sent, ensure_ascii=False, indent=2))
    print(f"ETAPA6 degrau1 {doc['status']} takes={doc['takes_ok']}/{len(takes)} sha256={sent['sha256']}")
    return doc["exit"]
if __name__ == "__main__": sys.exit(main())
