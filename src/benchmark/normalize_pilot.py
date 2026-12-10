"""AzSimple Hissə 3 — Hissə 5-in pilot_19 zero-shot çıxışlarını normallaşdırır.

Hissə 5-in lokal `runs/` qovluğundakı 19 pilot mətn çıxışlarında iki uyğunsuzluq var:
  1) ID-lər `law_001..bank_004` kimidir; repo (`parallel_v0.jsonl`, `src/eval/evaluate_outputs.py`)
     isə `{domain}_{sha1(clean_input(text))[:10]}` formatında uyğunlaşdırır.
  2) `pilot_19.jsonl`-dakı mənbə mətnlərdən `[57]..[65]` istinad nişanları təmizlənməmişdi,
     buna görə modellər `[57]`-ni siləndə `checks.py` səhvən "rəqəm itdi" göstərirdi.

Bu skript bütün 5 run-ı (identity + 4 açıq zero-shot model) kanonik ID-lərə və təmiz
mənbə mətninə çevirərək `runs/pilot19_<model>/` qovluğuna yazır (model çıxışları DƏYİŞDİRİLMİR).

İstifadə:
    python3 src/benchmark/normalize_pilot.py --hisse5 "/home/davud/Desktop/DL_Project/Hisse 5"
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

PILOT_RUNS = [
    "baseline_identity",
    "zeroshot_Qwen2.5-1.5B-Instruct",
    "zeroshot_Qwen2.5-3B-Instruct",
    "zeroshot_Llama-3.2-3B-Instruct",
    "zeroshot_gemma-2-2b-it",
]


def clean_input(text: str) -> str:
    text = re.sub(r"\s*\[\d+\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def make_sha_id(domain: str, text: str) -> str:
    return f"{domain}_{hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--hisse5", default="/home/davud/Desktop/DL_Project/Hisse 5")
    args = p.parse_args()

    hisse5 = Path(args.hisse5)
    runs_in = hisse5 / "runs"
    assert runs_in.exists(), f"Hisse 5 runs qovluğu tapılmadı: {runs_in}"

    id_map = {}
    for run_name in PILOT_RUNS:
        src_dir = runs_in / run_name
        src_file = src_dir / "outputs.jsonl"
        if not src_file.exists():
            print(f"[SKIP] Tapılmadı: {src_file}")
            continue

        out_dir = ROOT / "runs" / f"pilot19_{run_name}"
        out_dir.mkdir(parents=True, exist_ok=True)

        rows = []
        with open(src_file, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                cleaned_text = clean_input(rec["text"])
                sha_id = make_sha_id(rec["domain"], cleaned_text)
                id_map[rec["id"]] = sha_id
                rec["legacy_id"] = rec["id"]
                rec["id"] = sha_id
                rec["text"] = cleaned_text
                # Yalnız identity baseline üçün `simple` təmizlənmiş mənbəyə bərabər olmalıdır (LLM çıxışları DƏYİŞDİRİLMİR)
                if run_name == "baseline_identity":
                    rec["simple"] = {lv: cleaned_text for lv in ("usaq", "yeniyetme", "umumi")}
                rows.append(rec)

        with open(out_dir / "outputs.jsonl", "w", encoding="utf-8") as out:
            for r in rows:
                out.write(json.dumps(r, ensure_ascii=False) + "\n")

        params_src = src_dir / "params.json"
        if params_src.exists():
            params = json.loads(params_src.read_text(encoding="utf-8"))
        else:
            params = {"model": rows[0].get("model", run_name), "texts": len(rows)}
        params["normalized_from"] = str(src_dir.name)
        params["source_brackets_cleaned"] = True
        (out_dir / "params.json").write_text(
            json.dumps(params, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"[OK] {run_name} -> {out_dir.relative_to(ROOT)} ({len(rows)} mətn)")

    map_path = ROOT / "data" / "benchmark" / "pilot19_id_map.json"
    map_path.parent.mkdir(parents=True, exist_ok=True)
    map_path.write_text(json.dumps(id_map, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ID xəritəsi yazıldı: {map_path.relative_to(ROOT)} ({len(id_map)} mətn)")


if __name__ == "__main__":
    main()
