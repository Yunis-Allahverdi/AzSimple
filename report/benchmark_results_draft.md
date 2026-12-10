# Section IV. Experimental Results — Systematic LLM Benchmark (Hissə 3)

> **Author:** İlahə (Hissə 3 · Benchmark)  
> **Target Section:** Section IV-A / IV-B of the IEEE paper (`report/paper_draft.md`)  
> **Reproducibility:** Generated from raw unmodified outputs via `bash scripts/reproduce_benchmark.sh` (`seed=42`, prompt `v4`).  
> **Pending Plug-ins:** `[TBD: LoRA Qwen2.5-3B / Llama-3.2-3B]` (Part 5 GPU fine-tuning) and `[TBD: Gold-Test SARI & BERTScore-ref]` (Part 2 human-verified gold references).

---

## IV. Results

### A. Benchmark-50 Construction and Zero-Leakage Protocol
To evaluate commercial and open-weight LLMs without train–test contamination, we constructed **AzSimple-Bench50** (`data/benchmark/benchmark_50.jsonl`), a stratified 50-passage benchmark comprising **20 legislative clauses** (`qanun`, mean 37.1 words/sentence), **15 real 2026 Azerbaijani banking standard-terms clauses** (`bank`, mean 37.8 words/sentence, collected from public 2026 General/Standard Terms PDFs of ABB, Rabitabank, and PASHA Bank), and **15 formal news passages** (`xeber`, mean 16.0 words/sentence). All 35 `qanun` and `xeber` passages are drawn strictly from the held-out `test` hash bucket (`sha1("42" + id) % 100 < 10`) of `sources.jsonl`, and all 15 `bank` clauses are disjoint from `data/raw/bank.txt`, guaranteeing **0/50 overlap** with `train.jsonl` and `val.jsonl`.

Every model was evaluated with the identical versioned prompt (`src/prompts/v4.txt`) across all three readability tiers (`uşaq` ≤12 words/sentence, `yeniyetmə` ≤18, `ümumi` ≤25), yielding **150 raw outputs per model** (`N = 450` commercial outputs on Benchmark-50, plus `N = 150` identity baseline outputs and `N = 228` normalized zero-shot open-weight outputs across four 1.5B–3B models on Pilot-19 — **678 audited outputs** in total).

**Collection & Auditing Protocol Note (Experimental Rigor):** To remain within API cost limits (per project contingency rules), `deepseek-chat` was queried via 150 isolated single-level API calls (`temperature=0.3`), whereas `GPT-6.2 Sol (High)` and `Gemini Neon (High)` were queried via fresh/temporary web-chat sessions in 5-text × 3-level batches (10 fresh chats per model, default web reasoning settings, zero prior chat history). Because batched chat prompts allow the model to view all three target levels for a passage in one turn, this may confer a slight cross-level contrast advantage over isolated single-level API calls; we report this difference transparently as a methodological limitation. Similarly, our 6-category error taxonomy uses a **two-stage hybrid audit**: deterministic automated rule/linguistic/jargon/copy screening across all 678 outputs (`src/benchmark/populate_audit.py`), followed by targeted manual verification of flagged items and high-stakes legal/banking clauses (`19` explicitly annotated overrides and `10` verbatim case studies). Subtle semantic slips inside unflagged high-tier outputs remain possible and will be further audited during the shared 300–500 human verification pass.

---

### B. Overall Model Comparison: Three Distinct Performance Tiers

Table I summarizes overall readability control, automated red-line rule compliance (`src/checks.py` + raw format noise), and verified 6-category error taxonomy rates across commercial LLMs and open-weight zero-shot baselines.

**Table I — Overall Benchmark Comparison (Benchmark-50: `N=150`/model; Pilot-19 Open Zero-Shot: `N=57`/model)**

| Model | Suite (`N`) | Avg Sent (words) | Long Words% | Compression | Auto Clean% | Raw Format!% | Serious Red-Line Err% | Any Taxonomy Err% | SARI (Gold) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Identity baseline** (unchanged) | Bench-50 (150) | 31.0 | 31.7% | 1.00× | 11.3% | 0.0% | — | — | `[TBD]` *(47.05 on P19)* |
| **Gemini Neon (High)** | Bench-50 (150) | 12.3 | **27.9%** | 1.22× | **93.3%** | **0.0%** | 0.7% | **8.0%** | `[TBD]` |
| **GPT-6.2 Sol (High)** | Bench-50 (150) | **10.9** | 28.9% | 1.32× | 91.3% | **0.0%** | **0.0%** | 8.7% | `[TBD]` |
| **DeepSeek (`deepseek-chat`)** | Bench-50 (150) | 14.4 | 28.7% | 1.08× | 38.0% | **0.0%** | 11.3% | 70.0% | `[TBD]` |
| **Qwen2.5-3B-Instruct** *(Zero-Shot)* | Pilot-19 (57) | 11.7 | 34.4% | 1.33× | 22.8% | 89.5% | 50.9% | 84.2% | *(40.91 on P19)* |
| **Llama-3.2-3B-Instruct** *(Zero-Shot)* | Pilot-19 (57) | 26.4 | 34.8% | 1.00× | 14.0% | **0.0%** | 3.5%* | 96.5% | *(41.76 on P19)* |
| **gemma-2-2b-it** *(Zero-Shot)* | Pilot-19 (57) | 25.0 | 36.7% | 0.83× | 21.1% | 33.3% | 24.6% | 86.0% | *(37.36 on P19)* |
| **Qwen2.5-1.5B-Instruct** *(Zero-Shot)* | Pilot-19 (57) | 13.3 | 29.4% | 2.06× | 12.3% | 63.2% | 87.7% | 98.2% | *(38.67 on P19)* |
| **Local LoRA `Qwen2.5-3B` (Ours)** | Bench-50 (150) | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` (`X%` of GPT) |
| **Local LoRA `Llama-3.2-3B` (Bonus)** | Bench-50 (150) | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` (`X%` of GPT) |

*\*Llama-3.2-3B zero-shot has low serious-error rate solely because it copies complex originals near-verbatim (`26.4` words/sent, `96.5%` level mismatch).*

**Key Finding 1 — Sharp Three-Tier Performance Gap:**
1. **High-reasoning frontier models (`Gemini Neon High`, `GPT-6.2 Sol High`)** achieve >91% automated clean rates, **0.0% missing numbers**, **0.0% format noise**, and near-zero serious red-line errors (`0.0%–0.7%`). Notably, GPT produces shorter sentences (`10.9` vs `12.3` words) by expanding glosses (`1.32×` overall; `1.51×` on `uşaq`), while Gemini maintains higher overall compliance (`93.3%`) with tighter length (`1.22×`).
2. **Standard commercial API (`deepseek-chat`)** drops sharply to **38.0% automated clean rate**, **11.3% serious red-line error rate**, and **70.0% overall taxonomy error rate** (including `59.3%` sentence-length violations, `16.0%` near-verbatim copies, and `30.0%` unexplained legal/banking jargon at the `uşaq` tier).
3. **Zero-shot 1.5B–3B open-weight models fail completely in Azerbaijani:** Every open zero-shot model scores **lower SARI (`37.36–41.76`) than leaving the complex text unchanged (`47.05`)** on Pilot-19 (after cleaning `[57]–[65]` source citation tags that previously caused false-positive missing-number flags). This directly validates the necessity of Part 5's LoRA fine-tuning for privacy-preserving offline deployment.

---

### C. Disaggregated Results by Domain and Target Readability Level (Track 2)

**Table II — Domain Disaggregation on Benchmark-50 (`Auto Clean%` / `Serious Red-Line Err%` / `Any Err%`)**

| Model | `qanun` (N=60) | `bank` (N=45) | `xeber` (N=45) |
|---|---:|---:|---:|
| **Gemini Neon (High)** | **98.3%** / **0.0%** / **3.3%** | 82.2% / 2.2% / 15.6% | **97.8%** / **0.0%** / **6.7%** |
| **GPT-6.2 Sol (High)** | 93.3% / **0.0%** / 8.3% | **86.7%** / **0.0%** / **8.9%** | 93.3% / **0.0%** / 8.9% |
| **DeepSeek (`deepseek-chat`)** | 40.0% / 11.7% / 68.3% | **24.4%** / **17.8%** / **80.0%** | 48.9% / 4.4% / 62.2% |

**Table III — Target Readability Level Disaggregation (`Avg Sent Words` | `Auto Clean%` | `Serious Err%`)**

| Model | `uşaq` (≤12w, N=50) | `yeniyetmə` (≤18w, N=50) | `ümumi` (≤25w, N=50) |
|---|---:|---:|---:|
| **Identity (Source)** | 31.0w \| 0.0% \| — | 31.0w \| 6.0% \| — | 31.0w \| 28.0% \| — |
| **Gemini Neon (High)** | 9.6w \| **90.0%** \| 2.0% | 13.1w \| **92.0%** \| 0.0% | 14.3w \| **98.0%** \| 0.0% |
| **GPT-6.2 Sol (High)** | **8.6w** \| 86.0% \| **0.0%** | **11.7w** \| 90.0% \| **0.0%** | **12.5w** \| **98.0%** \| **0.0%** |
| **DeepSeek (`deepseek-chat`)** | 11.4w \| **20.0%** \| **22.0%** | 15.5w \| 32.0% \| 6.0% | 16.2w \| 62.0% \| 6.0% |

**Key Finding 2 — Banking (`bank`) Is Universally the Hardest Domain:** Across every single commercial model, banking standard terms exhibit the lowest clean rates and highest error rates (`Gemini Neon`: `82.2%` vs `98.3%` law; `GPT-6.2 Sol`: `86.7%` vs `93.3%`; `DeepSeek`: `24.4%` vs `40.0%`, with `17.8%` serious red-line errors in `bank`). Dense nested conditions (grace periods, unilateral interest hikes, cross-currency collateral deductions) and numerical bounds make banking clauses disproportionately brittle.

**Key Finding 3 — Extreme Simplification (`uşaq`) Amplifies Red-Line Risk:** For `deepseek-chat`, serious red-line errors jump from `6.0%` (`ümumi`/`yeniyetmə`) to **`22.0%` on `uşaq`**, while `yeniyetmə` (`15.5w`) and `ümumi` (`16.2w`) nearly collapse into identical sentence lengths (see `report/figures/fig1_readability_by_level.svg`).

---

### D. Six-Category Error Taxonomy and Qualitative Failure Analysis

**Table IV — Verified 6-Category Error Breakdown (% of audited outputs)**

| Model (N) | Meaning Loss | Cond./Excep. | Num./Date | Hallucination | Level Mismatch | Lang./Calque |
|---|---:|---:|---:|---:|---:|---:|
| **GPT-6.2 Sol (High)** (150) | 0.0% | 0.0% | 0.0% | 0.0% | 8.7% | 0.0% |
| **Gemini Neon (High)** (150) | 0.0% | 0.0% | 0.0% | 0.7% | 8.0% | 0.0% |
| **DeepSeek (`deepseek-chat`)** (150) | 2.7% | 4.0% | 0.7% | 8.0% | 66.7% | 2.0% |
| **Qwen2.5-3B-Instruct ZS** (57) | 1.8% | 7.0% | 0.0% | 43.9% | 84.2% | 7.0% |
| **Llama-3.2-3B-Instruct ZS** (57) | 1.8% | 1.8% | 0.0% | 1.8% | 96.5% | 1.8% |
| **gemma-2-2b-it ZS** (57) | 17.5% | 14.0% | 0.0% | 0.0% | 75.4% | 3.5% |
| **Qwen2.5-1.5B-Instruct ZS** (57) | 1.8% | 0.0% | 0.0% | 87.7% | 98.2% | 10.5% |

Our two-stage hybrid audit and close manual inspection of the top 10 failure cases (`data/benchmark/top10_errors.md`, visualized in `report/figures/fig4_error_taxonomy.svg`) expose five recurring, high-risk failure patterns invisible to surface metrics like SARI:
1. **Exception Inversion & Deletion (Open Models & DeepSeek):** On Labor Code Art. 16 (`qanun_64d958d44d`, Multiple Sclerosis protection), `gemma-2-2b-it` truncated the prohibition (*"yolverilməzdir"*) and both exceptions entirely; `Llama-3.2-3B` introduced a double negation (*"müvafiq işi yox deyil"*) inverting the legal rule; `Qwen2.5-3B` converted *"istisna olmaqla"* into a causal statement (*"Bununla bağlıdır"*). On Rabitabank clause 4.45 (`bank_9f2f9ca85c`), `deepseek-chat` inserted an unauthorized *"yalnız"* that muddled whether state duties are waived or payable upon 30-day loan cancellation.
2. **Misleading Financial Definitions (Hallucination):** When explaining banking jargon for children (`uşaq`), `deepseek-chat` defined a credit-card grace period (*güzəşt müddəti*) as *"extra time given to repay the loan"* rather than an interest-free window (`bank_d77d016c63`). Even `Gemini Neon (High)` glossed loan principal (*əsas məbləğ*) imprecisely as *"faizsiz borc"* (interest-free debt, `bank_b314413265`).
3. **Dropped Clause References & Binding Deadlines:** `deepseek-chat` deleted contractual clause numbers `27.15` and `27.16` while keeping a dangling reference *"həmin bənddə"* (`bank_c7222ecaa6`), and replaced PASHA Bank's binding 7-business-day extension notice deadline with vague *"gecikmədən"* alongside a Turkish calque (*"7 iş günü içində"*, `bank_e85f3054d9`).
4. **Attribution Loss & Legal Scope Drift:** On `qanun_74ac01e376`, `deepseek-chat` dropped *"qabaqcadan"* (prior consent) and broadened disciplinary transfer restrictions to all transfers; on `xeber_5a1db496ab`, it turned an attributed victim claim into objective fact.
5. **Methodological Takeaway (Automated Checks vs. Human Audit):** Automated regex checks (`src/checks.py`) flagged benign paraphrases (`7 təqvim günü keçənədək` → `7 təqvim günü ərzində` on `bank_f8ae41af0d` in both GPT and Gemini) as missing `-dək`, while missing subtle financial definition errors and legal scope broadening—demonstrating that reliable Azerbaijani simplification evaluation requires **pairing automated red-line checks with structured human error-taxonomy auditing**.

---

### Tools & Acknowledgements (Hissə 3 Disclosure)
- Benchmark source curation, API/chat collection runners (`src/benchmark/`), automated evaluation scripts, and SVG chart generation were developed with AI coding assistance (Gemini / Antigravity); all 15 public banking clauses, error taxonomy annotations, and Top 10 failure analyses were reviewed and approved by İlahə.
