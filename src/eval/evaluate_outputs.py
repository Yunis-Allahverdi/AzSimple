"""AzSimple — Bütün komanda üçün ortaq qiymətləndirmə skripti (Hissə 4).

Hissə 3 (Benchmark) və Hissə 5 (Lokal model) tərəfindən istifadə olunur.
İki JSONL formatını dəstəkləyir:
  1) Çoxsəviyyəli (parallel_v1.jsonl / zeroshot outputs.jsonl):
     {"id": "...", "domain": "qanun", "text": "...", "simple": {"usaq": "...", "yeniyetme": "...", "umumi": "..."}}
  2) Təksəviyyəli (data/train/test.jsonl):
     {"id": "...", "domain": "qanun", "level": "uşaq", "text": "...", "simple": "..."}

Nümunə istifadə:
  # 1) İstinad (gold) fayla qarşı tam qiymətləndirmə (SARI + BERTScore + oxunaqlılıq + qaydalar)
  python -m src.eval.evaluate_outputs --pred runs/zeroshot_Qwen/outputs.jsonl --ref data/generated/parallel_v1.jsonl --out runs/zeroshot_Qwen/eval.json

  # 2) İstinad olmadan (yalnız oxunaqlılıq + orijinala qarşı BERTScore + qayda yoxlaması)
  python -m src.eval.evaluate_outputs --pred data/generated/parallel_v1.jsonl --no-bertscore

  # 3) Sürətli CPU yoxlaması (BERTScore olmadan)
  python -m src.eval.evaluate_outputs --pred runs/baseline_identity/outputs.jsonl --ref data/generated/parallel_v1.jsonl --no-bertscore
"""

import argparse
from collections import defaultdict
from datetime import datetime
import json
import os
import sys

# Repo kökünü sys.path-a əlavə et ki, həm `python src/eval/evaluate_outputs.py`,
# həm də `python -m src.eval.evaluate_outputs` işləsin.
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.checks import check_level, level_problems
from src.eval.metrics import compute_bertscore_per_item, compute_sari
from src.eval.readability import LEVEL_MAP, LEVELS, readability_summary


def load_records(path: str) -> dict[tuple[str, str], dict]:
    """JSONL faylını (id, norm_level) açarlı lüğətə çevirir."""
    records: dict[tuple[str, str], dict] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            item_id = str(item["id"])
            src = item.get("text", "")
            domain = item.get("domain", "unknown")
            model = item.get("model", "")
            simple = item.get("simple")

            if isinstance(simple, dict):
                for raw_lvl, pred_text in simple.items():
                    lvl = LEVEL_MAP.get(raw_lvl, raw_lvl)
                    if pred_text is not None:
                        records[(item_id, lvl)] = {
                            "id": item_id,
                            "level": lvl,
                            "domain": domain,
                            "text": src,
                            "simple": str(pred_text),
                            "model": model,
                        }
            elif isinstance(simple, str):
                raw_lvl = item.get("level", "umumi")
                lvl = LEVEL_MAP.get(raw_lvl, raw_lvl)
                records[(item_id, lvl)] = {
                    "id": item_id,
                    "level": lvl,
                    "domain": domain,
                    "text": src,
                    "simple": simple,
                    "model": model,
                }
    return records


def _eval_rule_checks(pairs: list[dict]) -> dict:
    if not pairs:
        return {}
    clean = 0
    missing_num = 0
    missing_word = 0
    added_word = 0
    long_sent_items = 0
    format_noise = 0
    attr_fail = 0

    for row in pairs:
        c = check_level(row["text"], row["pred"], row["level"])
        if not level_problems(c):
            clean += 1
        if c["missing_numbers"]:
            missing_num += 1
        if c["missing_words"]:
            missing_word += 1
        if c["added_words"]:
            added_word += 1
        if c["long_sentences"] > 0:
            long_sent_items += 1
        if c["format_noise"]:
            format_noise += 1
        if not c["attribution_ok"]:
            attr_fail += 1

    n = len(pairs)
    return {
        "clean_rate": round(100.0 * clean / n, 2),
        "missing_numbers_rate": round(100.0 * missing_num / n, 2),
        "missing_words_rate": round(100.0 * missing_word / n, 2),
        "added_words_rate": round(100.0 * added_word / n, 2),
        "long_sentence_rate": round(100.0 * long_sent_items / n, 2),
        "format_noise_rate": round(100.0 * format_noise / n, 2),
        "attribution_fail_rate": round(100.0 * attr_fail / n, 2),
    }


def _avg_bertscore(rows: list[dict], field: str, model_type: str) -> dict:
    n = len(rows)
    return {
        "precision": round(sum(r[field]["precision"] for r in rows) / n, 2),
        "recall": round(sum(r[field]["recall"] for r in rows) / n, 2),
        "f1": round(sum(r[field]["f1"] for r in rows) / n, 2),
        "model_type": model_type,
    }


def evaluate_group(
    rows: list[dict],
    has_ref: bool,
    use_bertscore: bool,
    bertscore_model: str,
    sari_backend: str,
) -> dict:
    sources = [r["text"] for r in rows]
    preds = [r["pred"] for r in rows]
    refs = [r["ref"] for r in rows] if has_ref else None

    result: dict = {
        "count": len(rows),
        "readability_source": readability_summary(sources),
        "readability_pred": readability_summary(preds, sources=sources),
        "rule_checks": _eval_rule_checks(rows),
    }

    if has_ref and refs is not None:
        result["sari"] = compute_sari(
            sources, preds, [[r] for r in refs], backend=sari_backend
        )
        if use_bertscore:
            result["bertscore_vs_ref"] = _avg_bertscore(rows, "bs_ref", bertscore_model)

    if use_bertscore:
        result["bertscore_vs_source"] = _avg_bertscore(rows, "bs_src", bertscore_model)

    return result


def print_summary_table(report: dict):
    meta = report["meta"]
    print(f"Proqnoz faylı : {meta['pred_file']}")
    if meta["ref_file"]:
        print(f"İstinad faylı : {meta['ref_file']}")
    if meta["model"]:
        print(f"Model         : {meta['model']}")
    print(f"Nümunə sayı   : {meta['matched_pairs']} (səviyyə × mətn)")
    print()

    has_ref = bool(meta["ref_file"])
    has_bs = meta["bertscore_enabled"]

    cols = [
        f"{'Qrup':<14}",
        f"{'Say':>5}",
    ]
    if has_ref:
        cols.append(f"{'SARI':>7}")
    if has_bs and has_ref:
        cols.append(f"{'BS(ref)':>8}")
    if has_bs:
        cols.append(f"{'BS(src)':>8}")
    cols.extend(
        [
            f"{'Cümlə':>7}",
            f"{'Heca':>6}",
            f"{'Uzun%':>7}",
            f"{'Sıxılma':>8}",
            f"{'Təmiz%':>7}",
            f"{'Rəqəm!%':>8}",
        ]
    )
    header = " ".join(cols)
    print(header)
    print("-" * len(header))

    def _fmt_row(name: str, g: dict):
        parts = [f"{name:<14}", f"{g['count']:>5}"]
        if has_ref:
            parts.append(f"{g['sari']['sari']:>7.2f}")
        if has_bs and has_ref:
            parts.append(f"{g['bertscore_vs_ref']['f1']:>8.2f}")
        if has_bs:
            parts.append(f"{g['bertscore_vs_source']['f1']:>8.2f}")
        rp = g["readability_pred"]
        rc = g["rule_checks"]
        parts.extend(
            [
                f"{rp['avg_sentence_len']:>7.2f}",
                f"{rp['avg_syllables_per_word']:>6.2f}",
                f"{rp['long_word_ratio']:>6.1f}%",
                f"{rp['compression_ratio']:>8.3f}",
                f"{rc['clean_rate']:>6.1f}%",
                f"{rc['missing_numbers_rate']:>7.1f}%",
            ]
        )
        print(" ".join(parts))

    _fmt_row("ÜMUMİ", report["overall"])
    print("-" * len(header))
    for lvl in LEVELS:
        if lvl in report["by_level"]:
            _fmt_row(f"lvl:{lvl}", report["by_level"][lvl])
    if report["by_domain"]:
        print("-" * len(header))
        for dom in sorted(report["by_domain"]):
            _fmt_row(f"dom:{dom}", report["by_domain"][dom])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="AzSimple ortaq qiymətləndirmə skripti (SARI, BERTScore, oxunaqlılıq, qaydalar)."
    )
    parser.add_argument("--pred", required=True, help="Model çıxışları JSONL faylı")
    parser.add_argument(
        "--ref",
        default=None,
        help="İstinad (gold) JSONL faylı (SARI və BERTScore-vs-ref üçün)",
    )
    parser.add_argument(
        "--bertscore-model",
        default="xlm-roberta-base",
        help="BERTScore üçün çoxdilli model (standart: xlm-roberta-base)",
    )
    parser.add_argument(
        "--no-bertscore",
        action="store_true",
        help="BERTScore hesablamasını keç (sürətli CPU yoxlaması üçün)",
    )
    parser.add_argument(
        "--sari-backend",
        choices=["auto", "easse", "evaluate", "builtin"],
        default="auto",
        help="SARI backend seçimi (standart: auto)",
    )
    parser.add_argument(
        "--device",
        default=None,
        help="BERTScore cihazı: cuda / cpu (standart: avtomatik)",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Tam JSON hesabatını saxlamaq üçün fayl yolu",
    )
    args = parser.parse_args()

    if not os.path.exists(args.pred):
        print(f"Proqnoz faylı tapılmadı: {args.pred}", file=sys.stderr)
        sys.exit(1)
    if args.ref and not os.path.exists(args.ref):
        print(f"İstinad faylı tapılmadı: {args.ref}", file=sys.stderr)
        sys.exit(1)

    pred_recs = load_records(args.pred)
    ref_recs = load_records(args.ref) if args.ref else None

    rows = []
    if ref_recs is not None:
        common_keys = sorted(set(pred_recs.keys()) & set(ref_recs.keys()))
        if not common_keys:
            print(
                "Xəta: proqnoz və istinad faylları arasında uyğun (id, level) cütü tapılmadı.",
                file=sys.stderr,
            )
            sys.exit(1)
        for key in common_keys:
            p = pred_recs[key]
            r = ref_recs[key]
            rows.append(
                {
                    "id": p["id"],
                    "level": p["level"],
                    "domain": p["domain"] or r["domain"],
                    "text": r["text"] or p["text"],
                    "pred": p["simple"],
                    "ref": r["simple"],
                    "model": p["model"],
                }
            )
    else:
        for key in sorted(pred_recs.keys()):
            p = pred_recs[key]
            rows.append(
                {
                    "id": p["id"],
                    "level": p["level"],
                    "domain": p["domain"],
                    "text": p["text"],
                    "pred": p["simple"],
                    "ref": None,
                    "model": p["model"],
                }
            )

    models = sorted({r["model"] for r in rows if r["model"]})
    use_bs = not args.no_bertscore

    # BERTScore modelini yalnız bir dəfə yükləyib bütün sətirlər üçün bir gedişdə hesabla
    if use_bs:
        all_preds = [r["pred"] for r in rows]
        all_sources = [r["text"] for r in rows]
        bs_src_list = compute_bertscore_per_item(
            all_preds, all_sources, model_type=args.bertscore_model, device=args.device
        )
        for r, bs in zip(rows, bs_src_list):
            r["bs_src"] = bs
        if args.ref:
            all_refs = [r["ref"] for r in rows]
            bs_ref_list = compute_bertscore_per_item(
                all_preds, all_refs, model_type=args.bertscore_model, device=args.device
            )
            for r, bs in zip(rows, bs_ref_list):
                r["bs_ref"] = bs

    by_level_rows = defaultdict(list)
    by_domain_rows = defaultdict(list)
    for r in rows:
        by_level_rows[r["level"]].append(r)
        by_domain_rows[r["domain"]].append(r)

    report = {
        "meta": {
            "date": datetime.now().isoformat(timespec="seconds"),
            "pred_file": args.pred,
            "ref_file": args.ref,
            "model": ", ".join(models),
            "matched_pairs": len(rows),
            "sari_backend": args.sari_backend,
            "bertscore_enabled": use_bs,
            "bertscore_model": args.bertscore_model if use_bs else None,
        },
        "overall": evaluate_group(
            rows,
            has_ref=bool(args.ref),
            use_bertscore=use_bs,
            bertscore_model=args.bertscore_model,
            sari_backend=args.sari_backend,
        ),
        "by_level": {
            lvl: evaluate_group(
                by_level_rows[lvl],
                has_ref=bool(args.ref),
                use_bertscore=use_bs,
                bertscore_model=args.bertscore_model,
                sari_backend=args.sari_backend,
            )
            for lvl in LEVELS
            if lvl in by_level_rows
        },
        "by_domain": {
            dom: evaluate_group(
                by_domain_rows[dom],
                has_ref=bool(args.ref),
                use_bertscore=use_bs,
                bertscore_model=args.bertscore_model,
                sari_backend=args.sari_backend,
            )
            for dom in sorted(by_domain_rows)
        },
    }

    print_summary_table(report)

    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\nTam hesabat saxlanıldı: {args.out}")


if __name__ == "__main__":
    main()
