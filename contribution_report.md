# AzSimple — Contribution Report

DLE-AI-202 Final Project · Team 5 · Repository: `Yunis-Allahverdi/AzSimple`

The work was split into five parts. Each member owned one part and opened pull requests from their own branch, and every change reached `main` through a merge commit, so each member's commits remain visible in the Git history. All five members reviewed about 36 gold items each (182 in total).

Commit counts below are non-merge commits on `main`, from `git shortlog -sn --no-merges` on 16 Dec 2026. Commit counts do not measure effort; the table lists the actual work.

> **DRAFT — every member must check their own row and confirm (or correct) it before the PDF is produced.**

| Member | Part | Main contributions | Commits |
|---|---|---|---:|
| **Yunis Allahverdi** | 2. Parallel dataset · project lead | Project selection and plan; repository setup, PR reviews and merges. Simplification prompt v1→v4 and the v4/v5 ablation (`src/prompts/`). Data pipeline: `build_sources.py`, `generate.py`, `checks.py`, `export_train.py`. Built the dataset of 518 passages → 1,405 pairs with source-level splits and zero benchmark leakage. Gold review tooling (`src/gold/`) and the final gold merge (182 items). Ran the final LoRA training (Kaggle T4, `checkpoint-204`) and the Benchmark-50 generation; finalized the local-model README. Computed SARI against gold. Wrote paper sections III.B, IV, V and VI, the Abstract and the Introduction; README and reproduction instructions. | 18 |
| **İlahə Qədirli** | 3. Benchmark and error taxonomy | Benchmark-50 (50 passages including 15 curated 2026 public banking clauses with `DATA_PROVENANCE.md`, critical elements, 0% leakage). Collected outputs from DeepSeek, GPT-6.2 Sol and Gemini Neon (plus integrated Gemini Flash-Lite teacher outputs). Six-category error taxonomy, hybrid audit of 1,128 outputs, `top10_errors.md`, and 50-output human-validation tooling. `eval_all.py`, figures, IEEE LaTeX tables and `scripts/reproduce_benchmark.sh`. Zero-shot Benchmark-50 run and GPU BERTScore(src) on the team A100 slice. Integrated the final LoRA results into tables and figures; benchmark results draft; slide 4. | 9 |
| **Fariz İsgəndərli** | 4. Metrics, classifier, paper | Evaluation package `src/eval/` (SARI, BERTScore, Azerbaijani readability measures). Three-level readability classifier. Literature review. Pilot QLoRA run (387 pairs, RTX 3070 Ti) and its Benchmark-50 outputs. `--load_in_4bit` support in `train_lora.py`. Paper draft sections II and III (A, C–E); slide template. | 5 |
| **Fatimə Kazımlı** | 5. Local model and demo | Zero-shot screening of four open models (Pilot-19) and model selection. Scripts for zero-shot generation, the identity baseline, LoRA training (`train_lora.py`, checkpoint/resume), Slurm `train.sbatch`, benchmark generation and the Gradio demo. Smoke and trial runs on the course A100 server. | 5 |
| **Leyla Əliyeva** | 1. Level corpus | Corpus scripts for news cleaning, legislation and the finance pool; corpus merge and statistics; `DATA_CARD.md`. The textbook source was not used because of copyright, as documented in `DATA_CARD.md`. | 4 |

## Notes
- **Final training run.** Fatimə's part (Part 5) included the final training run. Yunis ran it on Kaggle using Fatimə's training script. The commit carries a `Co-authored-by` line for Fatimə.
- **AI assistance.** Team members used AI assistants for coding and drafting; see the AI Use Disclosure in the paper.
