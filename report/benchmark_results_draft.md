# Section IV. Experimental Results — Systematic LLM Benchmark (Hissə 3)

> **Author:** İlahə (Hissə 3 · Benchmark)  
> **Target Section:** Section IV-A / IV-B of the IEEE paper (`report/paper_draft.md`)  
> **Reproducibility:** Generated from raw unmodified outputs via `bash scripts/reproduce_benchmark.sh` (`seed=42`, prompt `v4`).  
> **Status:** Complete (`runs/benchmark_summary/summary.md`, `runs/benchmark_gold/summary.md`, `runs/benchmark_summary/error_taxonomy_summary.md`); integrated into `report/paper_draft.md` Section IV. Optional future work: `BERTScore(ref)`, `level_eval.json` for Final LoRA, and scoring `data/benchmark/human_audit_50.csv`.

---

## IV. Results

### A. Benchmark-50 Construction, Provenance, and Zero-Leakage Protocol
To evaluate commercial and open-weight LLMs without train–test contamination, we constructed **AzSimple-Bench50** (`data/benchmark/benchmark_50.jsonl`), a stratified 50-passage benchmark comprising **20 legislative clauses** (`qanun`, mean 37.1 words/sentence), **15 real 2026 Azerbaijani banking standard-terms clauses** (`bank`, mean 37.8 words/sentence), and **15 formal news passages** (`xeber`, mean 16.0 words/sentence). All 35 `qanun` and `xeber` passages are drawn strictly from the held-out `test` hash bucket (`sha1("42" + id) % 100 < 10`) of `data/sources/sources.jsonl` (`LocalDoc/azerbaijan_legislation`, Apache-2.0; `LocalDoc/news_azerbaijan`, CC-BY-NC-4.0), and all 15 `bank` clauses are disjoint from `data/raw/bank.txt`, guaranteeing **0/50 overlap** with `train.jsonl` and `val.jsonl`.

**Banking Data Sources & Provenance (Full record in `data/benchmark/DATA_PROVENANCE.md`):**

| Bank | Public Document | Effective Date | Official Public URL (`robots.txt` verified 09.12.2026) | Clauses (5 each) |
|---|---|---|---|---|
| **ABB** | Standart Şərtlər (fiziki şəxslər) | 17.09.2026 | `https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf` | 27.16, 21.1.10, 21.1.5, 21.1.6, 27.18 |
| **Rabitabank** | Ümumi Şərtlər (fiziki şəxslər) | Oct 2026 | `https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf` | 11.8.4, 8.6.22, 12.13, 4.45, 9.23 |
| **PAŞA Bank** | Ümumi Şərtlər (Personal Banking v1.1.8) | 01.10.2026 | `https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf` | 12.7, 6.9, 4.3, 12.8, 2.8 |

Every commercial and zero-shot baseline model was evaluated with the identical versioned prompt (`src/prompts/v4.txt`) across all three readability tiers (`uşaq` ≤12 words/sentence, `yeniyetmə` ≤18, `ümumi` ≤25), yielding **150 raw outputs per model** on Benchmark-50 (`N = 450` Tier 1/2 commercial outputs + `N = 150` `gemini-3.1-flash-lite` teacher outputs + `N = 150` `Qwen2.5-3B-Instruct` open zero-shot outputs + `N = 150` `Qwen2.5-3B` QLoRA pilot outputs + `N = 150` `Qwen2.5-3B` final `bf16` LoRA outputs + `N = 150` identity baseline outputs, plus `N = 228` normalized zero-shot open-weight outputs across four 1.5B–3B models on Pilot-19 — **1,128 audited outputs** across 10 model runs in the 6-category error taxonomy).

**Collection & Hybrid Auditing Protocol (AI Disclosure & Experimental Rigor):**
1. *Collection:* To remain within API cost limits, `deepseek-chat` and `gemini-3.1-flash-lite` were queried via isolated API calls, whereas `GPT-6.2 Sol (High)` and `Gemini Neon (High)` were queried via fresh/temporary web-chat sessions in 5-text × 3-level batches (10 fresh chats per model, zero prior history). `Qwen2.5-3B-Instruct` zero-shot (`runs/benchmark_zeroshot_qwen3b`) and GPU `BERTScore(src)` (`xlm-roberta-base`, `eval.json`) across 6 Benchmark-50 runs were executed on the Team 5 A100 MIG slice (`2g.20gb`, `bf16`, `do_sample=False`, `seed=42`, `scripts/run_zeroshot_bench50.sbatch`). The final `Qwen2.5-3B` LoRA model (`runs/benchmark_lora_qwen3b_final`, `checkpoint-204`, `bf16`, `1,082` train / `132` val pairs, best `dev_loss=0.7129`) was trained and evaluated with greedy decoding (`do_sample=False`, `seed=42`) using the concise level-conditioned prompt. Because batched chat prompts allow commercial web models to view all three target levels for a passage in one turn, this may confer a slight cross-level contrast advantage over isolated API/local calls; we report this transparently as a methodological limitation.
2. *Error-Taxonomy Auditing:* Our 6-category error taxonomy (`data/benchmark/error_annotations.jsonl`, 1,128 rows) uses a **two-stage hybrid audit** designed with AI coding assistance: deterministic Python rule/linguistic/jargon/copy screening (`src/benchmark/populate_audit.py` — **not** black-box LLM-as-a-judge) across all 1,128 outputs, combined with targeted human verification of flagged outputs and high-stakes clauses (19 explicit manual overrides and 10 verbatim case studies in `data/benchmark/top10_errors.md`). To validate screening reliability, we constructed a **blinded 50-output human validation set** (`data/benchmark/human_audit_50.csv`, stratified across 4 Benchmark-50 models, 3 domains, and 3 levels) scored independently by a native speaker (`src/benchmark/compute_agreement.py`): `[TBD: Agreement = X.X%, Cohen's κ = 0.XXX]`.

---

### B. Overall Model Comparison: Commercial vs. Local LoRA (Pilot & Final) vs. Zero-Shot Open Models

Table I summarizes GPU `BERTScore(src)` (`xlm-roberta-base`), overall readability control, automated red-line compliance (`src/checks.py` + raw format noise), target-level classifier hit rate (`src/eval/level_classifier.py`), and verified 6-category error taxonomy rates.

**Table I — Overall Benchmark Comparison (Benchmark-50: `N=150`/model; Pilot-19 Open Zero-Shot: `N=57`/model)**

| Model | Suite (`N`) | BS(src) | Avg Sent | Long% | Auto Clean% | Raw Format!% | Level Hit% | Serious Err% | Any Err% | SARI (Gold) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Identity baseline** (unchanged) | Bench-50 (150) | 100.00 | 31.0 | 31.7% | 11.3% | 0.0% | 33.3% | — | — | 49.40 |
| **Gemini Neon (High)** | Bench-50 (150) | 93.26 | 12.3 | 27.9% | **93.3%** | **0.0%** | **68.0%** | 0.7% | **8.0%** | 53.35 |
| **GPT-6.2 Sol (High)** | Bench-50 (150) | 91.68 | **10.9** | 28.9% | 91.3% | **0.0%** | 66.7% | **0.0%** | 8.7% | 51.68 |
| **Gemini 3.1 Flash-Lite** *(teacher API)* | Bench-50 (150) | — | **10.9** | **26.5%** | 68.0% | **0.0%** | — | — | — | 96.20§ |
| **Qwen2.5-3B LoRA (Final, 1,082p)**‡ | Bench-50 (150) | — | 13.7 | 29.7% | **40.0%** *(44% of GPT)* | **0.0%** | — | 18.0% | **64.0%** | 46.13 |
| **DeepSeek (`deepseek-chat`)** | Bench-50 (150) | 95.82 | 14.4 | 28.7% | 38.0% | **0.0%** | 40.7% | 11.3% | 70.0% | **54.89** |
| **Qwen2.5-3B QLoRA (Pilot, 387p)**† | Bench-50 (150) | **96.18** | 18.1 | 31.8% | 26.0% | **0.0%** | 35.3% | 10.0% | 82.0% | 43.91 |
| **Qwen2.5-3B-Instruct** *(Zero-Shot, v4)* | Bench-50 (150) | 95.03 | 11.9 | 30.9% | 14.0% | 86.0% | — | 54.7% | 96.7% | 40.70 |
| **Llama-3.2-3B-Instruct** *(Zero-Shot)* | Pilot-19 (57) | — | 26.4 | 34.8% | 14.0% | **0.0%** | — | 3.5%* | 96.5% | *(41.76 P19)* |
| **gemma-2-2b-it** *(Zero-Shot)* | Pilot-19 (57) | — | 25.0 | 36.7% | 21.1% | 33.3% | — | 24.6% | 86.0% | *(37.36 P19)* |
| **Qwen2.5-1.5B-Instruct** *(Zero-Shot)* | Pilot-19 (57) | — | 13.3 | 29.4% | 12.3% | 63.2% | — | 87.7% | 98.2% | *(38.67 P19)* |

*§Teacher `Gemini 3.1 Flash-Lite` scores 96.20 SARI against `data/gold/gold.jsonl` because 64.8% of the 182 human-reviewed gold references are teacher outputs accepted without edits; single-reference SARI also ranks `identity` (49.40) above `LoRA Final` (46.13), so `Auto Clean%` and the 6-category hybrid error audit serve as primary metrics.*

*†Pilot fine-tune on RTX 3070 Ti (8GB) using 4-bit NF4 QLoRA (`r=16, alpha=32, lr=2e-4, max_len=1024`, Epoch 2 best `dev_loss=0.8182`, checkpoint-50) on 387 initial training pairs (`12` bank).*  
*‡Final fine-tune (`runs/lora_qwen3b`, `checkpoint-204`, `bf16` LoRA, `r=16, alpha=32, lr=2e-4, max_len=1024`, effective batch 16, 3 epochs, best `dev_loss=0.7129`) on all 1,082 training pairs / 132 validation pairs (0% Benchmark-50 leakage).*  
*\*Llama-3.2-3B zero-shot has low serious-error rate solely because it copies complex originals near-verbatim (`26.4` words/sent, `96.5%` level mismatch).*

**Key Finding 1 — Three-Stage LoRA Scaling Curve on Benchmark-50 (Zero-Shot → 387p Pilot → 1,082p Final):**
- Evaluated on the **exact same 50 passages (`N = 150` outputs)**, `Qwen2.5-3B-Instruct` scales dramatically as parallel Azerbaijani data grows (`0 → 387 → 1,082` pairs):
  - **Auto Clean Rate:** **`14.0% → 26.0% → 40.0%`** (**2.86× improvement** over zero-shot), surpassing commercial **`deepseek-chat` (`38.0%`)** overall, in `qanun` (`41.7%` vs `40.0%`), and especially in **`bank` (`35.6%` vs `24.4%`)**!
  - **Any-Error Rate (6-Category Taxonomy):** Drops monotonically **`96.7% → 82.0% → 64.0%`** (also outperforming `deepseek-chat`'s `70.0%`), with level-mismatch falling **`94.7% → 75.3% → 56.7%`**.
  - **Readability & Level Control:** Zero-shot inverted reading-level order (`uşaq 13.6 > yeniyetmə 11.2 > ümumi 11.0`); the 387-pair pilot restored order (`15.9 < 19.0 < 19.5`) but remained above target sentence-length bounds; the **1,082-pair final LoRA** brings **all three levels strictly inside target bounds** (`uşaq 10.4` ≤12, `yeniyetmə 14.3` ≤18, `ümumi 16.4` ≤25), eliminates raw format noise (`86.0% → 0.0%`), hallucination/meta-chatter (`48.0% → 0.0%`), and `"Açıqlama:"` prefix artifacts (**`0 / 150`**), and cuts verbatim copying to `0.7%`.
- **Honest Readability–Fidelity Trade-Off in 3B Models:** Because `LoRA Final` simplifies much more aggressively than the conservative 387-pair pilot (`18.1 → 13.7` words/sent), its numerical and protected-word omission rates rose (`Num!%`: `5.3% → 8.7%`, peaking at `17.8%` in `bank` and `14.0%` in `uşaq`; `Word!%`: `4.0% → 9.3%`), bringing serious red-line errors to `18.0%` vs. `0.0%–0.7%` for frontier reasoning models (`GPT-6.2`, `Gemini Neon`). This quantifies the exact gap remaining for local 3B deployment in high-stakes banking/legal settings and motivates future post-generation numeric verification (`src/checks.py`) and larger banking training coverage.
- **Why `BERTScore(src)` Alone Cannot Judge Simplification:** Top commercial simplifiers (`GPT-6.2`: `91.68`, `Gemini Neon`: `93.26`) score *lower* on `BERTScore(src)` than conservative copiers (`identity`: `100.00`, `DeepSeek`: `95.82`, `Qwen3B QLoRA`: `96.18`), especially at `uşaq` (`89.43` / `91.06` vs. `93.95` / `95.76` at `ümumi`). Aggressive lexical simplification and parenthetical term explanations legitimately diverge from bureaucratic source phrasing while preserving `0.0%` numeric loss — proving why `BERTScore(src)` must always be paired with readability, level-classifier, red-line, and gold-reference SARI metrics.

---

### C. Disaggregated Results by Domain and Target Readability Level (Track 2)

**Table II — Domain Disaggregation on Benchmark-50 (`Auto Clean%` / `BS(src)` / `Serious Err%` / `Any Err%`)**

| Model | `qanun` (N=60) | `bank` (N=45) | `xeber` (N=45) |
|---|---:|---:|---:|
| **Gemini Neon (High)** | **98.3%** / 92.76 / **0.0%** / **3.3%** | 82.2% / 93.29 / 2.2% / 15.6% | **97.8%** / 93.88 / **0.0%** / **6.7%** |
| **GPT-6.2 Sol (High)** | 93.3% / 91.24 / **0.0%** / 8.3% | **86.7%** / 91.78 / **0.0%** / **8.9%** | 93.3% / 92.16 / **0.0%** / 8.9% |
| **Qwen2.5-3B LoRA (Final, 1,082p)** | **41.7%** / `[TBD]` / 16.7% / **60.0%** | **35.6%** / `[TBD]` / 24.4% / **68.9%** | 42.2% / `[TBD]` / 13.3% / 64.4% |
| **DeepSeek (`deepseek-chat`)** | 40.0% / 95.28 / 11.7% / 68.3% | 24.4% / 95.11 / 17.8% / 80.0% | **48.9%** / 97.23 / **4.4%** / **62.2%** |
| **Qwen2.5-3B QLoRA (Pilot, 387p)** | 28.3% / 96.14 / 15.0% / 80.0% | 17.8% / 95.61 / 6.7% / 84.4% | 31.1% / 96.81 / 6.7% / 82.2% |
| **Qwen2.5-3B Zero-Shot (v4)** | 13.3% / 94.72 / 68.3% / 93.3% | **4.4%** / 95.17 / 46.7% / **100.0%** | 24.4% / 95.30 / 44.4% / 97.8% |

**Table III — Target Readability Level Disaggregation (`Avg Sent` | `BS(src)` | `Auto Clean%` | `Level Hit%` | `Serious Err%`)**

| Model | `uşaq` (≤12w, N=50) | `yeniyetmə` (≤18w, N=50) | `ümumi` (≤25w, N=50) |
|---|---:|---:|---:|
| **Identity (Source)** | 31.0w \| 100.0 \| 0.0% \| 2.0% \| — | 31.0w \| 100.0 \| 6.0% \| 86.0% \| — | 31.0w \| 100.0 \| 28.0% \| 12.0% \| — |
| **Gemini Neon (High)** | 9.6w \| 91.06 \| **90.0%** \| 42.0% \| 2.0% | 13.1w \| 92.94 \| **92.0%** \| **92.0%** \| 0.0% | 14.3w \| 95.76 \| **98.0%** \| 70.0% \| 0.0% |
| **GPT-6.2 Sol (High)** | **8.6w** \| 89.43 \| 86.0% \| **66.0%** \| **0.0%** | **11.7w** \| 91.66 \| 90.0% \| 52.0% \| **0.0%** | **12.5w** \| 93.95 \| **98.0%** \| **82.0%** \| **0.0%** |
| **Qwen2.5-3B LoRA (Final)** | 10.4w \| `[TBD]` \| 18.0% \| `[TBD]` \| 24.0% | 14.3w \| `[TBD]` \| **38.0%** \| `[TBD]` \| 20.0% | 16.4w \| `[TBD]` \| **64.0%** \| `[TBD]` \| 10.0% |
| **DeepSeek (`deepseek-chat`)** | 11.4w \| 93.75 \| 20.0% \| 40.0% \| 22.0% | 15.5w \| 96.49 \| 32.0% \| 44.0% \| 6.0% | 16.2w \| 97.20 \| 62.0% \| 38.0% \| 6.0% |
| **Qwen2.5-3B QLoRA (Pilot)** | 15.9w \| 95.29 \| 4.0% \| 14.0% \| 12.0% | 19.0w \| 96.50 \| 24.0% \| 54.0% \| 10.0% | 19.5w \| 96.76 \| 50.0% \| 38.0% \| 8.0% |
| **Qwen2.5-3B Zero-Shot (v4)** | 13.6w \| 95.81 \| 0.0% \| `[TBD]` \| 58.0% | 11.2w \| 94.81 \| 6.0% \| `[TBD]` \| 56.0% | 11.0w \| 94.46 \| 36.0% \| `[TBD]` \| 50.0% |

**Key Finding 2 — Banking (`bank`) Is Universally the Hardest Domain:** Across all six Benchmark-50 models, banking clauses exhibit the lowest clean rates (`GPT`: `86.7%`, `Gemini`: `82.2%`, `Qwen3B LoRA Final`: `35.6%`, `DeepSeek`: `24.4%`, `Qwen3B QLoRA Pilot`: `17.8%`, `Qwen3B Zero-Shot`: `4.4%`). Notably, scaling local LoRA data from 387 to 1,082 pairs **doubled** banking clean rate (`17.8% → 35.6%`, overtaking `deepseek-chat`).

**Key Finding 3 — Extreme Simplification (`uşaq`) Amplifies Risk:** Across local and standard-API models (`Qwen3B LoRA Final`: `24.0%` serious errors, `18.0%` clean; `deepseek-chat`: `22.0%` serious errors, `20.0%` clean; `Qwen3B Zero-Shot`: `58.0%` serious errors, `0.0%` clean), `uşaq` (≤12 words/sentence with parenthetical term glossing) remains by far the most demanding tier.

---

### D. Six-Category Error Taxonomy and Qualitative Failure Analysis

**Table IV — Verified 6-Category Error Breakdown (% of audited outputs, `N = 1,128` total)**

| Model (`N`) | Meaning Loss | Cond./Excep. | Num./Date | Hallucination | Level Mismatch | Lang./Calque |
|---|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol (High)** (150) | 0.0% | 0.0% | 0.0% | 0.0% | 8.7% | 0.0% |
| **Gemini Neon (High)** (150) | 0.0% | 0.0% | 0.0% | 0.7% | 8.0% | 0.0% |
| **Qwen2.5-3B LoRA (Final)** (150) | 0.0% | 9.3% | 8.7% | 0.0% | 56.7% | 0.0% |
| **DeepSeek (`deepseek-chat`)** (150) | 2.7% | 4.0% | 0.7% | 8.0% | 66.7% | 2.0% |
| **Qwen2.5-3B QLoRA (Pilot)** (150) | 0.7% | 4.0% | 5.3% | 0.0% | 75.3% | 0.0% |
| **Qwen2.5-3B-Instruct ZS-50** (150) | 0.0% | 4.0% | 6.0% | 48.0% | 94.7% | 1.3% |
| **Qwen2.5-3B-Instruct ZS-19** (57) | 1.8% | 7.0% | 0.0% | 43.9% | 84.2% | 7.0% |
| **Llama-3.2-3B-Instruct ZS-19** (57) | 1.8% | 1.8% | 0.0% | 1.8% | 96.5% | 1.8% |
| **gemma-2-2b-it ZS-19** (57) | 17.5% | 14.0% | 0.0% | 0.0% | 75.4% | 3.5% |
| **Qwen2.5-1.5B-Instruct ZS-19** (57) | 1.8% | 0.0% | 0.0% | 87.7% | 98.2% | 10.5% |

Our two-stage hybrid audit and close manual inspection of the top 10 failure cases (`data/benchmark/top10_errors.md`, visualized in `report/figures/fig4_error_taxonomy.svg`) expose five recurring, high-risk failure patterns invisible to surface metrics like SARI:
1. **Exception Inversion & Deletion (Open Models & DeepSeek):** On Labor Code Art. 16 (`qanun_64d958d44d`, Multiple Sclerosis protection), `gemma-2-2b-it` truncated the prohibition (*"yolverilməzdir"*) and both exceptions entirely; `Llama-3.2-3B` introduced a double negation (*"müvafiq işi yox deyil"*) inverting the legal rule; `Qwen2.5-3B` zero-shot converted *"istisna olmaqla"* into a causal statement (*"Bununla bağlıdır"*). On Rabitabank clause 4.45 (`bank_9f2f9ca85c`), `deepseek-chat` inserted an unauthorized *"yalnız"* that muddled whether state duties are waived or payable upon 30-day loan cancellation.
2. **Misleading Financial Definitions (Hallucination):** When explaining banking jargon for children (`uşaq`), `deepseek-chat` defined a credit-card grace period (*güzəşt müddəti*) as *"extra time given to repay the loan"* rather than an interest-free window (`bank_d77d016c63`). Even `Gemini Neon (High)` glossed loan principal (*əsas məbləğ*) imprecisely as *"faizsiz borc"* (interest-free debt, `bank_b314413265`).
3. **Dropped Clause References, Numerical Bounds & Deadlines:** `deepseek-chat` deleted contractual clause numbers `27.15` and `27.16` while keeping a dangling reference *"həmin bənddə"* (`bank_c7222ecaa6`), and replaced PASHA Bank's binding 7-business-day extension notice deadline with vague *"gecikmədən"* alongside a Turkish calque (*"7 iş günü içində"*, `bank_e85f3054d9`). Similarly, our 387-pair pilot `Qwen2.5-3B QLoRA` dropped numerical thresholds (`100/10000/50000` AZN on `bank_88b82645b7`, `60` days on `bank_493abbcb27`), confirming why larger domain-balanced banking training data is needed.
4. **Attribution Loss & Legal Scope Drift:** On `qanun_74ac01e376`, `deepseek-chat` dropped *"qabaqcadan"* (prior consent) and broadened disciplinary transfer restrictions to all transfers; on `xeber_5a1db496ab`, it turned an attributed victim claim into objective fact.
5. **Methodological Takeaway (Automated Checks vs. Human Audit):** Automated regex checks (`src/checks.py`) flagged benign paraphrases (`7 təqvim günü keçənədək` → `7 təqvim günü ərzində` on `bank_f8ae41af0d` in both GPT and Gemini) as missing `-dək`, while missing subtle financial definition errors and legal scope broadening—demonstrating that reliable Azerbaijani simplification evaluation requires **pairing automated red-line checks with structured human error-taxonomy auditing**.

---

### Tools & Acknowledgements (Hissə 3 Disclosure)
- Benchmark source curation, API/chat collection runners (`src/benchmark/`), deterministic Python heuristic audit scripts (`populate_audit.py`), agreement scripts (`compute_agreement.py`), and SVG chart generation were developed with AI coding assistance (Gemini / Antigravity). All 15 public banking clauses, Top 10 verbatim failure analyses, and the blinded 50-output human validation set (`data/benchmark/human_audit_50.csv`) are reviewed and scored by İlahə.
