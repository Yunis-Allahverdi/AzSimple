"""AzSimple Hissə 3 — Məqalə (IEEE) və Slayd 4 üçün qrafik və cədvəl generatoru.

Əlavə paket olmadan təmiz vektor SVG qrafikləri (və `matplotlib` varsa PNG/PDF) yaradır:
  1. `fig1_readability_by_level.svg`  — Səviyyə üzrə cümlə uzunluğu (orijinal → ümumi → yeniyetmə → uşaq)
  2. `fig2_rule_violations.svg`       — Model üzrə qırmızı-xətt qayda pozuntuları (təmiz%, rəqəm!, söz!, format!)
  3. `fig3_domain_clean_rate.svg`     — Domenlər üzrə (qanun / bank / xeber) təmiz çıxış faizi
  4. `ieee_tables.tex`                — IEEE məqalə üçün hazır LaTeX cədvəlləri (Overall, Domain, Level)

İstifadə:
    python3 src/benchmark/make_report_assets.py --summary runs/benchmark_summary/summary.json
"""

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PALETTE = ["#2563EB", "#059669", "#D97706", "#DC2626", "#7C3AED", "#0891B2", "#BE185D", "#4B5563", "#65A30D"]
LEVELS = ["umumi", "yeniyetme", "usaq"]
LEVEL_LABELS = {"umumi": "Ümumi (≤25)", "yeniyetme": "Yeniyetmə (≤18)", "usaq": "Uşaq (≤12)"}
DOMAINS = ["qanun", "bank", "xeber"]


def short_name(run_name: str) -> str:
    return run_name.replace("benchmark_", "").replace("pilot19_", "").replace("zeroshot_", "ZS:")


def svg_grouped_bar(title: str, subtitle: str, groups: list[str], series: list[tuple[str, list[float]]],
                    y_max: float, y_label: str, ref_lines: list[tuple[float, str]] | None = None,
                    w: int = 860) -> str:
    h = 420
    ml, mr, mt, mb = 72, 24, 72, 92
    pw, ph = w - ml - mr, h - mt - mb

    n_g = max(len(groups), 1)
    n_s = max(len(series), 1)
    gw = pw / n_g
    bw = min(28.0, (gw * 0.72) / n_s)
    grp_font = 10.5 if n_g >= 7 else 12
    val_font = 9 if n_g >= 7 else 10

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'style="font-family:Inter,Arial,sans-serif;background:#ffffff">',
        f'<text x="{ml}" y="28" font-size="17" font-weight="700" fill="#111827">{html.escape(title)}</text>',
        f'<text x="{ml}" y="48" font-size="12" fill="#6B7280">{html.escape(subtitle)}</text>',
    ]

    # Grid & Y axis
    for i in range(6):
        yv = y_max * i / 5
        y = mt + ph - (yv / y_max) * ph
        parts.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{w-mr}" y2="{y:.1f}" stroke="#E5E7EB" stroke-width="1"/>')
        parts.append(f'<text x="{ml-10}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#4B5563">{yv:.0f}</text>')

    parts.append(
        f'<text x="20" y="{mt + ph/2:.1f}" transform="rotate(-90 20 {mt + ph/2:.1f})" '
        f'text-anchor="middle" font-size="12" fill="#374151">{html.escape(y_label)}</text>'
    )

    # Optional horizontal reference lines
    for rv, rlbl in (ref_lines or []):
        if 0 < rv <= y_max:
            ry = mt + ph - (rv / y_max) * ph
            parts.append(f'<line x1="{ml}" y1="{ry:.1f}" x2="{w-mr}" y2="{ry:.1f}" stroke="#EF4444" stroke-dasharray="4,4" stroke-width="1.2"/>')
            parts.append(f'<text x="{w-mr-4}" y="{ry-4:.1f}" text-anchor="end" font-size="10" fill="#DC2626">{html.escape(rlbl)}</text>')

    # Bars
    for gi, glbl in enumerate(groups):
        gx = ml + gi * gw + (gw - n_s * bw) / 2
        for si, (sname, vals) in enumerate(series):
            val = vals[gi] if gi < len(vals) else 0.0
            bh = max(0.0, min(val, y_max) / y_max * ph)
            bx = gx + si * bw
            by = mt + ph - bh
            col = PALETTE[si % len(PALETTE)]
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw-2:.1f}" height="{bh:.1f}" rx="3" fill="{col}"/>')
            parts.append(
                f'<text x="{bx + (bw-2)/2:.1f}" y="{by-4:.1f}" text-anchor="middle" font-size="{val_font}" fill="#1F2937">{val:.1f}</text>'
            )
        cx = ml + (gi + 0.5) * gw
        parts.append(f'<text x="{cx:.1f}" y="{mt+ph+20}" text-anchor="middle" font-size="{grp_font}" font-weight="600" fill="#1F2937">{html.escape(glbl)}</text>')

    # Axes border
    parts.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" stroke="#9CA3AF" stroke-width="1.2"/>')
    parts.append(f'<line x1="{ml}" y1="{mt+ph}" x2="{w-mr}" y2="{mt+ph}" stroke="#9CA3AF" stroke-width="1.2"/>')

    # Legend
    lx = ml
    ly = h - 30
    for si, (sname, _) in enumerate(series):
        col = PALETTE[si % len(PALETTE)]
        parts.append(f'<rect x="{lx}" y="{ly-10}" width="12" height="12" rx="2" fill="{col}"/>')
        parts.append(f'<text x="{lx+17}" y="{ly}" font-size="11" fill="#374151">{html.escape(sname)}</text>')
        lx += max(110, len(sname) * 7 + 34)
        if lx > w - 120:
            lx = ml
            ly += 18

    parts.append("</svg>")
    return "\n".join(parts)


def make_latex_tables(results: list[dict]) -> str:
    has_ref = any(r.get("has_ref") for r in results)
    has_bs = any("bertscore_vs_source" in r.get("overall", {}) for r in results)
    has_lvl = any("level_hit_rate" in r.get("overall", {}) for r in results)
    lines = [
        "% Auto-generated by src/benchmark/make_report_assets.py (AzSimple Hissə 3)",
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{AzSimple Benchmark-50: Overall Model Comparison}",
        "\\label{tab:benchmark-overall}",
    ]
    cols = ["Model", "N"]
    if has_ref:
        cols.append("SARI")
    if has_bs:
        cols.append("BS(src)")
    cols += ["SentLen", "Long\\%", "Clean\\%", "NumErr\\%", "WordErr\\%", "FmtErr\\%"]
    if has_lvl:
        cols.append("Lvl\\%")
    lines.append("\\begin{tabular}{l" + "r" * (len(cols) - 1) + "}")
    lines.append("\\toprule")
    lines.append(" & ".join(cols) + " \\\\")
    lines.append("\\midrule")
    for r in results:
        g = r["overall"]
        rp, rc, ex = g["readability_pred"], g["rule_checks"], g["extra"]
        name = short_name(r["run"]).replace("_", "\\_")
        row = [name, str(g["count"])]
        if has_ref:
            row.append(f"{g['sari']['sari']:.2f}" if "sari" in g else "--")
        if has_bs:
            bs = g.get("bertscore_vs_source", {}).get("f1")
            row.append(f"{bs:.2f}" if bs is not None else "--")
        row += [
            f"{rp['avg_sentence_len']:.1f}",
            f"{rp['long_word_ratio']:.1f}",
            f"{rc['clean_rate']:.1f}",
            f"{rc['missing_numbers_rate']:.1f}",
            f"{rc['missing_words_rate']:.1f}",
            f"{ex['raw_format_noise_rate']:.1f}",
        ]
        if has_lvl:
            lv = g.get("level_hit_rate")
            row.append(f"{lv:.1f}" if lv is not None else "--")
        lines.append(" & ".join(row) + " \\\\")
    lines.extend(["\\bottomrule", "\\end{tabular}", "\\end{table}", ""])
    return "\n".join(lines)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--summary", default=str(ROOT / "runs/benchmark_summary/summary.json"))
    p.add_argument("--out-dir", default=str(ROOT / "report/figures"))
    args = p.parse_args()

    raw_results = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    # Yalnız tam 50/50 (N>=150) benchmark run-larını qrafiklərə və IEEE cədvəlinə daxil et (natamam 13/50 barları çıxar)
    full_results = [r for r in raw_results if r.get("texts", 0) >= 50]
    results = full_results if full_results else raw_results
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Readability progression by level
    series_len = []
    for r in results:
        vals = [r["by_level"].get(lv, {}).get("readability_pred", {}).get("avg_sentence_len", 0.0) for lv in LEVELS]
        series_len.append((short_name(r["run"]), vals))
    y_max_len = max([35.0] + [v for _, vs in series_len for v in vs]) * 1.15
    svg1 = svg_grouped_bar(
        "Səviyyə Nəzarəti: Orta Cümlə Uzunluğu (söz)",
        "AzSimple Benchmark-50 — hədəf limitlər: ümumi ≤25, yeniyetmə ≤18, uşaq ≤12",
        [LEVEL_LABELS[lv] for lv in LEVELS],
        series_len,
        y_max=y_max_len,
        y_label="Orta cümlə uzunluğu (söz)",
        ref_lines=[(25, "Ümumi limit (25)"), (18, "Yeniyetmə limit (18)"), (12, "Uşaq limit (12)")],
    )
    (out_dir / "fig1_readability_by_level.svg").write_text(svg1, encoding="utf-8")

    # 2. Red-line rule violations
    metrics_labels = ["Təmiz %", "Rəqəm itkisi %", "Qorunan söz %", "Format səs-küyü %"]
    series_rules = []
    for r in results:
        rc, ex = r["overall"]["rule_checks"], r["overall"]["extra"]
        series_rules.append((
            short_name(r["run"]),
            [rc["clean_rate"], rc["missing_numbers_rate"], rc["missing_words_rate"], ex["raw_format_noise_rate"]],
        ))
    svg2 = svg_grouped_bar(
        "Qırmızı-Xətt Qayda Yoxlamaları (Ümumi)",
        "Təmiz % yüksək olması yaxşıdır; itki və format səs-küyü aşağı olmalıdır",
        metrics_labels,
        series_rules,
        y_max=100.0,
        y_label="Faiz (%)",
    )
    (out_dir / "fig2_rule_violations.svg").write_text(svg2, encoding="utf-8")

    # 3. Domain breakdown (clean_rate)
    series_dom = []
    for r in results:
        vals = [r["by_domain"].get(d, {}).get("rule_checks", {}).get("clean_rate", 0.0) for d in DOMAINS]
        series_dom.append((short_name(r["run"]), vals))
    svg3 = svg_grouped_bar(
        "Domenlər Üzrə Təmiz Çıxış Faizi (Track 2)",
        "Qanun (20), Bank (15) və Xəbər (15) mətnlərində avtomatik qayda uyğunluğu",
        ["Qanun", "Bank / Maliyyə", "Xəbər"],
        series_dom,
        y_max=100.0,
        y_label="Təmiz çıxış (%)",
    )
    (out_dir / "fig3_domain_clean_rate.svg").write_text(svg3, encoding="utf-8")

    # 4. LaTeX table
    (out_dir / "ieee_tables.tex").write_text(make_latex_tables(results), encoding="utf-8")

    # 5. Error taxonomy chart (if error_taxonomy_summary.json exists)
    tax_path = ROOT / "runs" / "benchmark_summary" / "error_taxonomy_summary.json"
    if tax_path.exists():
        tax = json.loads(tax_path.read_text(encoding="utf-8"))
        b50 = tax.get("suites", {}).get("benchmark50", {}).get("overall", {})
        p19 = tax.get("suites", {}).get("pilot19", {}).get("overall", {})
        short_map = {
            "GPT-6.2 Sol (High)": "GPT-6.2",
            "Gemini Neon (High)": "Gemini-Neon",
            "deepseek-chat": "DeepSeek",
            "Qwen2.5-3B-LoRA (final)": "LoRA-Final",
            "Qwen2.5-3B-QLoRA (pilot)": "QLoRA-Pilot",
            "Llama-3.2-3B-LoRA": "Llama3B-LoRA",
            "Qwen2.5-3B-Instruct (ZS-50)": "ZS50:Qwen3B",
            "Qwen2.5-3B-ZeroShot": "ZS50:Qwen3B",
            "Llama-3.2-3B-Instruct (ZS-50)": "ZS50:Llama3B",
            "Llama-3.2-3B-ZeroShot": "ZS50:Llama3B",
            "Qwen/Qwen2.5-3B-Instruct": "ZS19:Qwen3B",
            "meta-llama/Llama-3.2-3B-Instruct": "ZS19:Llama3B",
            "google/gemma-2-2b-it": "ZS19:Gemma2B",
            "Qwen/Qwen2.5-1.5B-Instruct": "ZS19:Qwen1.5B",
        }
        combined = []
        for m, st in b50.items():
            combined.append((short_map.get(m, m), st))
        for m, st in p19.items():
            short = short_map.get(m, "ZS19:" + m.split("/")[-1].replace("-Instruct", ""))
            combined.append((short, st))
        if combined:
            groups = [name for name, _ in combined]
            s_serious = ("Ciddi Red-Line Səhv%", [st["serious_error_rate"] for _, st in combined])
            s_level = ("Səviyyə Uyğunsuzluğu%", [st["rates"]["seviyyeye_uygun_deyil"] for _, st in combined])
            s_format = ("Format Səs-küyü%", [st["format_noise_rate"] for _, st in combined])
            svg4 = svg_grouped_bar(
                "6-Kateqoriyalı Səhv Taksonomiyası: Kommersiya, LoRA (Pilot vs Final) və Açıq Zero-Shot",
                "Benchmark-50 (N=150/model) və Pilot-19 (ZS19, N=57/model) üzrə ciddi red-line, səviyyə və format səhv faizləri",
                groups,
                [s_serious, s_level, s_format],
                y_max=100.0,
                y_label="Səhv faizi (%)",
                w=1120 if len(groups) >= 10 else (1040 if len(groups) >= 9 else (960 if len(groups) >= 7 else 860)),
            )
            (out_dir / "fig4_error_taxonomy.svg").write_text(svg4, encoding="utf-8")

    print("Qrafiklər və LaTeX cədvəli yaradıldı ->", out_dir)
    for fn in sorted(out_dir.iterdir()):
        print(" -", fn.name)


if __name__ == "__main__":
    main()
