"""AzSimple Hissə 3 — 6-kateqoriyalı Səhv Taksonomiyası üzrə təsdiqlənmiş audit skripti.

Bütün 450 kommersiya çıxışını (`GPT-6.2 Sol (High)`, `Gemini Neon (High)`, `deepseek-chat`)
və 228 açıq zero-shot çıxışını (`Qwen2.5-3B-Instruct`, `Llama-3.2-3B-Instruct`,
`Qwen2.5-1.5B-Instruct`, `gemma-2-2b-it`) vahid, təkrarlana bilən qaydalar + əl ilə yoxlanılmış
semantik/hüquqi düzəlişlər əsasında işarələyir və `data/benchmark/annotations/*.csv` fayllarını yazır.

İstifadə:
    python3 src/benchmark/populate_audit.py
    python3 src/benchmark/annotate.py summarize --dir data/benchmark/annotations
"""

import csv
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
from checks import LEVELS, az_lower, check_level, level_problems

ERROR_COLS = [
    "mena_itkisi",
    "sert_istisna_atilib",
    "reqem_tarix_sehvi",
    "halusinasiya",
    "seviyyeye_uygun_deyil",
    "dil_sehvi_kalka",
]
RAW_EXTRA_NOISE_RE = re.compile(r"```|\"\"\"")

# Real türk/rus kalkaları və qrammatik səhvlər (yalnız orijinalda olmayanlar)
CALQUE_RE = re.compile(
    r"\b(?:gün|iş günü|ay|il|saat|müddət)\w*\s+içində\b|"
    r"faiz\w*\s+[^.]{0,20}\barta\s+bilər\b|"
    r"\bbir\s+tərəfli\b|"
    r"\b(?:olarak|umarım|değil|eğer|çünkü|veya|için|ancak|fakat|hakkında|"
    r"tarafından|bulunmaktadır|gerekmektedir|cümle|sözleşme|tüketici|müşteri|"
    r"dovlet|məncıqları|cümlyorunuzun|qorumaqlaşdırılması)\b",
    re.IGNORECASE,
)

# `usaq` səviyyəsində mötərizədə izah olunmalı olan çətin hüquqi/bank terminləri (v4 qaydası)
USAQ_JARGON = [
    "annuitet", "taksit", "akseptsiz", "kommersiya məzənnəsi", "çarpaz məzənnə",
    "normativ hüquqi", "konklyudent", "sərbəst tədavül", "iqtisadi-siyasət",
    "birtərəfli qaydada", "intizam tənbehi", "sanitariya", "bəyannamə",
    "rekvizit", "protokol", "memorandum", "kompensasiya", "depozit", "girov",
    "dəbbə pulu", "penya", "komissiya", "identifikasiya",
]

# Prompt echo / meta-commentary hallucinations typical of small zero-shot models
META_HALLUC_RE = re.compile(
    r"oxu\s+səviyyəsi|sinif\s+oxu\s+səviyyə|sadələşdirmə\s+mütəxəssisi|"
    r"sadələşdirildi:|sadələşdirilməsi:|cümlənin\s+ən\s+çox\s+\d+|bu\s+mətn\s+üçün",
    re.IGNORECASE,
)

# Manual verified overrides from close human inspection of outputs:
# key: (run_name, id, level) -> dict of explicit overrides + notes + top10 flag
MANUAL_VERIFIED = {
    # --- False-positive cleanup: `7 gün keçənədək` -> `7 gün ərzində` preserves exact deadline ---
    ("benchmark_gpt-6.2-sol-high", "bank_f8ae41af0d", "yeniyetme"): {
        "sert_istisna_atilib": 0,
        "notes": "Avtomatik -dək yalançı həyəcanı: 'ən geci 7 təqvim günü ərzində' dəqiq müddəti saxlayır.",
    },
    ("benchmark_gpt-6.2-sol-high", "bank_f8ae41af0d", "umumi"): {
        "sert_istisna_atilib": 0,
        "notes": "Avtomatik -dək yalançı həyəcanı: 'ən geci 7 təqvim günü ərzində' dəqiq müddəti saxlayır.",
    },
    ("benchmark_gemini-neon-high", "bank_f8ae41af0d", "yeniyetme"): {
        "sert_istisna_atilib": 0,
        "notes": "Avtomatik -dək yalançı həyəcanı: 'ən geci 7 təqvim günü ərzində' dəqiq müddəti saxlayır.",
    },
    # --- Verified subtle edge-case findings on GPT-6.2 Sol (High) & Gemini Neon (High) ---
    ("benchmark_gpt-6.2-sol-high", "qanun_f0b12bd032", "usaq"): {
        "seviyyeye_uygun_deyil": 1,
        "severity_1_to_3": "1",
        "top10_candidate": "1",
        "notes": "v4 Qayda 4 pozulub: termin izahlarını mötərizədə deyil, iki bağlı hüquqi cümlənin arasına 3 ayrıca müstəqil cümlə kimi salıb (sıxılma 1.51x).",
    },
    ("benchmark_gemini-neon-high", "bank_b314413265", "usaq"): {
        "halusinasiya": 1,
        "severity_1_to_3": "2",
        "top10_candidate": "1",
        "notes": "Qeyri-dəqiq maliyyə termin izahı: 'əsas məbləği (faizsiz borc)' — əsas məbləğ (principal) faizsiz borc deyil, götürülən ilkin kredit məbləğidir.",
    },
    # --- Verified severe failures on DeepSeek (`deepseek-chat`) ---
    ("benchmark_deepseek-chat", "qanun_74ac01e376", "usaq"): {
        "mena_itkisi": 1,
        "sert_istisna_atilib": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "'qabaqcadan' və 'əmək müqaviləsi ilə' atılıb; 'müdiriyyətin təşəbbüsü ilə' -> 'öz istəyi olmadan' genişlənib; 'intizam tənbehi' məhdudiyyəti genişləndirilib.",
    },
    ("benchmark_deepseek-chat", "bank_9f2f9ca85c", "umumi"): {
        "sert_istisna_atilib": 1,
        "halusinasiya": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "İstisna sahəsi dolaşıb/tərsinə çevrilib ('Bu istisna yalnız dövlət rüsumu və xidmət haqlarına aiddir: həmin məbləğlər istisna olunur') + icazəsiz 'yalnız' əlavəsi.",
    },
    ("benchmark_deepseek-chat", "bank_c7222ecaa6", "usaq"): {
        "reqem_tarix_sehvi": 1,
        "mena_itkisi": 1,
        "seviyyeye_uygun_deyil": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "Həm 27.15, həm 27.16 bənd nömrələri atılıb, lakin sonda 'həmin bənddə yazılmış qaydada' istinadı boşluqda qalıb; 'Taksit' termini izahsızdır.",
    },
    ("benchmark_deepseek-chat", "bank_d77d016c63", "usaq"): {
        "halusinasiya": 1,
        "seviyyeye_uygun_deyil": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "Səhv maliyyə termin izahı: 'güzəşt müddəti (kreditin qaytarılması üçün verilən əlavə vaxt)' — əslində faizsiz ödəniş müddətidir; 'Taksit' izahsız qalıb.",
    },
    ("benchmark_deepseek-chat", "bank_e85f3054d9", "usaq"): {
        "sert_istisna_atilib": 1,
        "dil_sehvi_kalka": 1,
        "severity_1_to_3": "2",
        "top10_candidate": "1",
        "notes": "Məcburi 'həmin müddətdən gec olmayaraq' (7 iş günü) bildiriş limiti atılıb ('gecikmədən' yazılıb) + türk kalkası ('7 iş günü içində').",
    },
    ("benchmark_deepseek-chat", "xeber_5a1db496ab", "usaq"): {
        "mena_itkisi": 1,
        "severity_1_to_3": "2",
        "notes": "Sitat aidiyyəti itdi (v4 Qayda 6): 'naməlum şəxs tələsik ona yaxınlaşıb. Əlini çiyninə toxundurub' iddia yox, fakt kimi yazılıb.",
    },
    ("benchmark_deepseek-chat", "xeber_cdc78d5bf5", "usaq"): {
        "mena_itkisi": 1,
        "halusinasiya": 1,
        "severity_1_to_3": "2",
        "notes": "Məna sürüşməsi: 'əsas düymə / zəka düyməsi' -> 'əsas açar / zəka açarı'; 'sübut olunub' -> 'göstərib'.",
    },
    ("benchmark_deepseek-chat", "bank_afa6b5f870", "usaq"): {
        "dil_sehvi_kalka": 1,
        "severity_1_to_3": "2",
        "notes": "Qrammatik təsirlik səhvi: 'faiz dərəcəsini 5%-ə qədər arta bilər' ('artıra bilər' əvəzinə).",
    },
    ("benchmark_deepseek-chat", "bank_9f2f9ca85c", "usaq"): {
        "sert_istisna_atilib": 0,
        "notes": "'qaytarıldığı günədək' -> 'qaytardığı günə qədər' (-dək sinonimlə qorunub).",
    },
    # --- Verified catastrophic failures on Pilot-19 Open Zero-Shot Models ---
    ("pilot19_zeroshot_gemma-2-2b-it", "qanun_64d958d44d", "usaq"): {
        "mena_itkisi": 1,
        "sert_istisna_atilib": 1,
        "seviyyeye_uygun_deyil": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "Fəlakətli kəsmə: 'yolverilməzdir' (qadağan hökmü), 'xitam vermək' və hər iki hüquqi istisna tam silinib — qanun yarımçıq ifadəyə çevrilib.",
    },
    ("pilot19_zeroshot_gemma-2-2b-it", "qanun_f489096ccc", "usaq"): {
        "mena_itkisi": 1,
        "sert_istisna_atilib": 1,
        "dil_sehvi_kalka": 1,
        "severity_1_to_3": "3",
        "notes": "'istisna olmaqla' silinib (istisna tərsinə çevrilib), məxfilik cümləsi tam atılıb, qrammatika pozulub ('İnsanlar virusu').",
    },
    ("pilot19_zeroshot_Llama-3.2-3B-Instruct", "qanun_64d958d44d", "usaq"): {
        "mena_itkisi": 1,
        "sert_istisna_atilib": 1,
        "dil_sehvi_kalka": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "İkiqat inkarla hüquqi şərtin tərsinə çevrilməsi: 'müvafiq işi olmadığı' -> 'müvafiq işi yox deyil' (mənası tam əksinə dönüb!).",
    },
    ("pilot19_zeroshot_Qwen2.5-3B-Instruct", "qanun_64d958d44d", "usaq"): {
        "sert_istisna_atilib": 1,
        "mena_itkisi": 1,
        "seviyyeye_uygun_deyil": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "'istisna olmaqla' atılıb və istisna səbəbə çevrilib ('Bununla bağlıdır, işəgötürənin müvafiq işi olmadığı...'); əlavə olaraq ```markdown blokundadır.",
    },
    ("pilot19_zeroshot_Qwen2.5-1.5B-Instruct", "bank_da0bb31cfd", "usaq"): {
        "halusinasiya": 1,
        "seviyyeye_uygun_deyil": 1,
        "dil_sehvi_kalka": 1,
        "severity_1_to_3": "3",
        "top10_candidate": "1",
        "notes": "Prompt təkrarı və halüsinasiya: bank bəndinin nömrəsini sinif kimi oxuyub ('Bu mətn 5.2. sinif oxu səviyyəsidir'), orijinalı kopyalayıb.",
    },
}


def audit_run(run_dir: Path, sources_map: dict, out_dir: Path):
    run_name = run_dir.name
    suite = "pilot19" if run_name.startswith("pilot19_") else "benchmark50"
    rows = [json.loads(l) for l in open(run_dir / "outputs.jsonl", encoding="utf-8") if l.strip()]

    out_csv = out_dir / f"{run_name}_annotations.csv"
    fieldnames = [
        "id", "domain", "level", "model", "suite",
        "original_text", "critical_elements", "model_output",
        "auto_flags", "format_noise",
        *ERROR_COLS,
        "severity_1_to_3", "top10_candidate", "notes",
    ]

    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            sid = r["id"]
            src = r["text"]
            src_low = az_lower(src)
            src_meta = sources_map.get(sid, {})
            crit = src_meta.get("critical_elements", {})
            crit_str = " | ".join(
                filter(None, [
                    "NUM: " + ",".join(crit.get("numbers_dates", [])) if crit.get("numbers_dates") else "",
                    "PROT: " + ",".join(crit.get("protected_words", [])) if crit.get("protected_words") else "",
                    "NOTES: " + " ; ".join(crit.get("manual_notes", [])) if crit.get("manual_notes") else "",
                ])
            )

            for lv in LEVELS:
                out_txt = r.get("simple", {}).get(lv, "")
                out_low = az_lower(out_txt)
                c = check_level(src, out_txt, lv)
                probs = level_problems(c)
                fmt = int(c["format_noise"] or bool(RAW_EXTRA_NOISE_RE.search(out_txt)))
                sim = difflib.SequenceMatcher(None, src_low, out_low).ratio()
                comp = len(out_txt.split()) / max(len(src.split()), 1)

                # Base audit signals
                mena = int((not c["attribution_ok"]) or (comp < 0.55))
                sert = int(bool(c["missing_words"]))
                reqem = int(bool(c["missing_numbers"]))
                halus = int(bool(c["added_words"]) or bool(META_HALLUC_RE.search(out_txt)))

                # Level mismatch: sentence cap violation OR near-verbatim copy (sim >= 0.88) OR unexplained jargon in usaq
                unexplained = False
                if lv == "usaq":
                    for j in USAQ_JARGON:
                        idx = out_low.find(j)
                        if idx != -1 and "(" not in out_txt[idx : idx + len(j) + 45]:
                            unexplained = True
                            break
                seviyye = int(c["long_sentences"] > 0 or sim >= 0.88 or unexplained or bool(META_HALLUC_RE.search(out_txt)))

                # Calque / grammar check (only matches NOT present in source)
                dil = 0
                for m in CALQUE_RE.finditer(out_txt):
                    if not re.search(re.escape(m.group(0)), src, re.IGNORECASE):
                        dil = 1
                        break

                model_label = r.get("model", run_name)
                if run_name == "benchmark_lora_qwen3b_final":
                    model_label = "Qwen2.5-3B-LoRA (final)"
                elif run_name == "benchmark_lora_qwen3b":
                    model_label = "Qwen2.5-3B-QLoRA (pilot)"
                elif run_name == "benchmark_lora_llama3b":
                    model_label = "Llama-3.2-3B-QLoRA"
                elif run_name == "benchmark_zeroshot_qwen3b":
                    model_label = "Qwen2.5-3B-Instruct (ZS-50)"
                elif run_name == "benchmark_zeroshot_llama3b":
                    model_label = "Llama-3.2-3B-Instruct (ZS-50)"

                rec = {
                    "id": sid,
                    "domain": r["domain"],
                    "level": lv,
                    "model": model_label,
                    "suite": suite,
                    "original_text": src,
                    "critical_elements": crit_str,
                    "model_output": out_txt,
                    "auto_flags": " ".join(probs) if probs else "OK",
                    "format_noise": fmt,
                    "mena_itkisi": mena,
                    "sert_istisna_atilib": sert,
                    "reqem_tarix_sehvi": reqem,
                    "halusinasiya": halus,
                    "seviyyeye_uygun_deyil": seviyye,
                    "dil_sehvi_kalka": dil,
                    "severity_1_to_3": "",
                    "top10_candidate": "",
                    "notes": "",
                }

                # Apply verified manual overrides
                ov = MANUAL_VERIFIED.get((run_name, sid, lv))
                if ov:
                    rec.update(ov)

                # Auto-assign severity if any error present and not manually set
                if not rec["severity_1_to_3"]:
                    if rec["reqem_tarix_sehvi"] or rec["sert_istisna_atilib"] or rec["mena_itkisi"]:
                        rec["severity_1_to_3"] = "3"
                    elif rec["halusinasiya"] or rec["dil_sehvi_kalka"]:
                        rec["severity_1_to_3"] = "2"
                    elif rec["seviyyeye_uygun_deyil"]:
                        rec["severity_1_to_3"] = "1"
                    else:
                        rec["severity_1_to_3"] = "0"

                w.writerow(rec)
    print(f"[OK] Audit yazıldı: {out_csv.name} ({len(rows) * 3} sətir)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sources_map = {
        json.loads(l)["id"]: json.loads(l)
        for l in open(ROOT / "data/benchmark/benchmark_50_sources.jsonl", encoding="utf-8")
        if l.strip()
    }
    out_dir = ROOT / "data" / "benchmark" / "annotations"
    out_dir.mkdir(parents=True, exist_ok=True)

    targets = [
        "benchmark_gpt-6.2-sol-high",
        "benchmark_gemini-neon-high",
        "benchmark_deepseek-chat",
        "benchmark_lora_qwen3b_final",
        "benchmark_lora_qwen3b",
        "benchmark_lora_llama3b",
        "benchmark_zeroshot_qwen3b",
        "benchmark_zeroshot_llama3b",
        "pilot19_zeroshot_Qwen2.5-3B-Instruct",
        "pilot19_zeroshot_Llama-3.2-3B-Instruct",
        "pilot19_zeroshot_Qwen2.5-1.5B-Instruct",
        "pilot19_zeroshot_gemma-2-2b-it",
    ]
    for t in targets:
        d = ROOT / "runs" / t
        if (d / "outputs.jsonl").exists():
            audit_run(d, sources_map, out_dir)


if __name__ == "__main__":
    main()
