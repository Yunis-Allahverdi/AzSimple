# AzSimple: Neural Text Simplification and Readability-Controlled Benchmarking for Azerbaijani

> **Status:** Draft of Sections II (*Related Work*) and III (*Methodology*) for the IEEE / TSAR / SIGTURK paper (Hissə 4, Həftə 2).  
> **Note:** `[TBD]` markers indicate final experimental numbers to be filled once Hissə 1 (corpus), Hissə 2 (gold test), Hissə 3 (benchmark), and Hissə 5 (GPU fine-tuning) complete.

---

## II. Related Work

### A. Readability-Controlled Text Simplification
Automatic Text Simplification (ATS) aims to reduce lexical and syntactic complexity while preserving original meaning. Early neural approaches focused on generic sentence simplification, whereas recent work emphasizes **audience-specific readability control**. Martin et al. [1] introduced ACCESS, demonstrating that conditioning sequence-to-sequence models on explicit control tokens (length ratio, lexical complexity, syntactic depth) enables fine-grained control over output difficulty. The TSAR workshop series has formalized this direction: the TSAR-2022 shared task [2] benchmarked multilingual lexical simplification across English, Spanish, and Portuguese, revealing substantial performance gaps between English and lower-resource languages. More recently, the TSAR 2025 shared task on Readability-Controlled Text Simplification (RCTS) [3] evaluated 48 systems from 20 teams simplifying B2+ paragraphs to target CEFR levels (A1, A2, B1), finding that Large Language Models (LLMs) paired with iterative verification and readability classifiers dominate, while legacy automatic metrics begin to saturate. Discussions at READIxTSAR 2026 [4] further underscored that readability scores alone can mask semantic drift and must be paired with meaning-preservation checks.

### B. Multilingual Benchmarks and Evaluation Metrics
Evaluating simplification requires balancing simplicity against faithfulness. Xu et al. [5] proposed **SARI**, which measures n-gram *keep*, *add*, and *delete* operations against both source and reference texts; Alva-Manchego et al. [6] standardized its computation in **EASSE** to ensure cross-study reproducibility. Because lexical paraphrasing can evade surface n-gram overlap, **BERTScore** [7] is widely adopted alongside SARI to capture contextual semantic similarity.

To address English-centric bias, Martin et al. [8] proposed **MUSS**, mining multilingual paraphrases from large monolingual corpora, and Ryan et al. [9] unified 27 non-English resources across 12 languages in **MultiSim**. On the LLM side, Kew et al. [10] introduced **BLESS**, benchmarking 44 LLMs on sentence simplification across Wikipedia, news, and medical domains. Crucially, neither MultiSim nor BLESS includes Azerbaijani or any Turkic language, nor do they systematically audit legal/financial condition preservation.

### C. Low-Resource Distillation and Turkic Language Processing
In data-scarce settings, frontier LLMs are increasingly used to bootstrap synthetic parallel corpora, which are then distilled into compact local models via parameter-efficient fine-tuning such as **QLoRA** [11] (4-bit NormalFloat quantization with low-rank adapters). Within Turkic NLP—galvanized by the **SIGTURK** workshop series (ACL 2024; EACL 2026) [12] and open Azerbaijani foundation models such as DOLLMA/aLLMA [13]—simplification remains severely underexplored. Prior studies in Turkish examined lexical simplification under agglutinative morphology [14] and zero-shot GPT-4o document simplification for CEFR language learners [15]. To the best of our knowledge, **AzSimple** is the first work to (i) construct a three-level parallel simplification dataset for Azerbaijani legal, banking, and news texts, (ii) establish a systematic LLM error benchmark targeting factual and legal-condition preservation, and (iii) evaluate a QLoRA-distilled 3B local model for privacy-sensitive, offline deployment.

---

## III. Methodology

### A. Task Formulation and Three-Level Readability Schema
Given an input text $x$ in Azerbaijani (typically a complex legal, banking/financial, or formal news passage) and a target readability level $l \in \{\text{uşaq}, \text{yeniyetmə}, \text{ümumi}\}$, the goal is to generate a simplified text $y$ that matches the linguistic complexity of level $l$ while strictly preserving all factual and legal constraints. The three levels are calibrated to Azerbaijan's national school curriculum:

| Target Level | Calibration Source | Max Sentence Length | Linguistic Guidelines |
|---|---|---|---|
| **Uşaq** (Child) | Grades 1–4 textbooks | ≤ 12 words | Short sentences, everyday vocabulary; technical terms omitted or explained simply. |
| **Yeniyetmə** (Teen) | Grades 5–9 textbooks | ≤ 18 words | Medium-length sentences; core domain terms retained and explained on first mention. |
| **Ümumi** (General) | Grades 10–11 + news | ≤ 25 words | Adult reader; simplified syntax and register, all legal clauses and exceptions intact. |

**Red-Line Preservation Rule:** Across all levels, simplification must never alter or drop numbers, dates, attributions, or legal/logical qualifiers (e.g., *"yalnız"* [only], *"istisna olmaqla"* [except], *"-dək"* [until], *"heç bir"* [no/none], *"əgər"* [if]).

### B. Data Construction and Quality Assurance

No public Azerbaijani text simplification corpus exists, so we construct a parallel dataset in which each complex source passage is paired with three simplifications, one per reading level (child, teen, general).

**Source passages.** We collect 964 candidate passages from two openly licensed corpora. *Legislation* passages come from LocalDoc/azerbaijan_legislation (Apache-2.0). Because the corpus is sentence-segmented, we reassemble numbered clauses within each legal act and discard amendment acts, decree boilerplate (signatures, publication references, imperative "approve/instruct" formulas) and clauses that contain no rule-bearing expression (rights, obligations, prohibitions, conditions, exceptions, deadlines, amounts). At most two clauses are taken per act to increase diversity. *News* passages come from LocalDoc/news_azerbaijan (CC BY-NC 4.0; source: axar.az), with one paragraph sampled per article and URLs, photo/video credits and advertising removed. Passages are restricted to 25–110 words and deduplicated. We add 19 manually selected pilot passages (Labour Code articles 15–16 and a bank's standard terms) and the 15 banking passages of the benchmark set (public terms-and-conditions documents of three Azerbaijani banks, see `data/benchmark/DATA_PROVENANCE.md`).

**Generation.** Each passage is simplified separately for each level with `gemini-3.1-flash-lite` (temperature 0.3) and a single zero-shot prompt (v4) that defines the three levels by reading difficulty (grades 1–4, 5–9 and adult readers) and states seven red-line rules: keep every number, date, amount and deadline; keep each condition and exception attached to the rule it modifies; never add or remove restrictive modifiers (*yalnız*, *mütləq*, *heç vaxt*, *təxminən*); add no information beyond short glossing of terms; keep vague source text vague; keep reported speech attributed to its speaker; and write in standard literary Azerbaijani. The same prompt is used in the benchmark (Section III.C), so training data and evaluation share one task definition. Under the free API tier (500 requests/day, frequent 503 overload errors) we processed 518 passages (300 legislation, 199 news, 19 banking; mean length 56.2 words), i.e. 1,554 level-specific outputs.

**Prompt ablation (v4 vs. v5).** To reduce API cost we tested v5, which returns all three levels in one JSON response (one request instead of three). On the 19 pilot passages v5 produced better-separated levels (child–general character similarity 0.20 vs. 0.28; mean sentence length 7.4 / 11.5 / 14.2 vs. 8.1 / 13.9 / 13.1 words), but it compressed outputs systematically (length ratio 0.85 / 0.91 / 1.00 vs. 1.13 / 1.17 / 1.22) and tripled the number of automatically detected errors (6 vs. 2), dropping legal conditions such as "in cases defined by the Code of Administrative Offences" and inserting restrictive words absent from the source. Since preserving legal conditions is the central requirement of this work, v4 was kept despite its three-fold request cost. Generating several levels in one call thus trades meaning preservation for efficiency.

**Automatic verification.** Every output is checked by an Azerbaijani rule suite (`src/checks.py`) with Azerbaijani-aware case folding (İ→i, I→ı). An output is **discarded** if it (1) loses a number present in the source, (2) loses a protected legal marker (*istisna*, *-dək*, *yalnız*, *heç vaxt*, …; *-dək* is disambiguated from verbs such as *edək/gedək*), (3) adds a restrictive modifier absent from the source, (4) contains markdown or citation artifacts, or (5) drops a reporting verb attached to a quotation. Over-long sentences (above 12 / 18 / 25 words for child / teen / general) and the loss of the intensifier *heç bir* (the negation is kept in the verb) are recorded but not discarded. Of 1,554 outputs, 149 (9.6%) were discarded (59 protected-marker losses, 47 added modifiers, 43 number losses), leaving **1,405 source–simplification pairs**.

**Splits.** Splitting is done at the source-passage level (`sha1(seed+id) mod 100`, 80/10/10, seed 42), so the three simplifications of a passage never cross splits. All benchmark passages are forced into the test split (47 of 50 remain after filtering; 3 lost all levels). The final splits are train 1,082 pairs (382 passages), validation 132 (45) and test 191 (68); benchmark overlap with train/validation is zero. The dataset is far below the 10k pairs typical for fine-tuning; we attribute this to the free-tier quota and to the verification filter and treat the resulting model as a low-resource baseline.

**Gold references.** Reference-based metrics require human-verified targets. Five native-speaker team members review 182 items, all 150 benchmark outputs (50 passages × 3 levels) plus 32 further test pairs, about 36 items each, with the three levels of a passage assigned to the same annotator. For each item the annotator minimally edits the Gemini output into a correct reference (missing conditions, numbers or exceptions restored; added content removed; wrong glosses fixed) and rates the original output for meaning preservation (0/1), preservation of numbers and conditions (0/1), level appropriateness (0/1) and fluency (1–5). Annotation was done without AI assistance. Because references are post-edited model outputs, reference-based scores may favour systems stylistically close to Gemini; we therefore report reference-free measures (readability, rule checks, BERTScore against the source) alongside SARI.

**Limitations of the data.** All passages come from two domains plus a small banking set; the general level often stays close to the source (its mean sentence length is below the teen level in the generated data); the child level is defined by reading difficulty, not by child-appropriate content; and the news subset is licensed for non-commercial use only.

**Table: Dataset statistics**

| | Passages | Pairs | Legislation | News | Banking |
|---|---|---|---|---|---|
| Train | 382 | 1,082 | 637 | 433 | 12 |
| Validation | 45 | 132 | 78 | 54 | 0 |
| Test | 68 | 191 | 82 | 71 | 38 |
| **Total** | **495** | **1,405** | 797 | 558 | 50 |

(518 generated passages; 23 lost all three levels to the filter, including 3 benchmark passages, so 47 benchmark passages are in the test split.)

**Table: v4 vs. v5 (19 pilot passages)**

| | v4 (3 calls) | v5 (1 call, JSON) |
|---|---|---|
| Length ratio (child / teen / general) | 1.13 / 1.17 / 1.22 | 0.85 / 0.91 / 1.00 |
| Mean sentence length (words) | 8.1 / 13.9 / 13.1 | 7.4 / 11.5 / 14.2 |
| Child–general similarity | 0.28 | 0.20 |
| Automatic errors (16 passages × 3) | 2 | 6 |

### C. Systematic LLM Benchmark and Error Taxonomy
On a stratified pilot set of 50 complex texts (~20 legal, ~15 banking/finance, ~15 news) with pre-extracted critical elements (numbers, dates, conditions, exceptions), we evaluate commercial and open LLMs (GPT, Gemini, Claude, DeepSeek, and local open-weight models) using the exact same prompt (`v4`). Outputs are annotated under a 6-category **error taxonomy**:
1. *Meaning loss* (core proposition altered or omitted)
2. *Dropped condition / exception* (legal qualifiers removed)
3. *Number / date error* (numerical distortion or omission)
4. *Hallucination* (unsupported facts added)
5. *Level mismatch* (output fails target readability tier)
6. *Linguistic error / calque* (grammatical errors or Turkish/Russian calques)

### D. Privacy-Preserving Local Model Distillation (QLoRA)
To support confidential legal and banking documents that cannot be sent to external APIs, we fine-tune compact 3B open-weight instruction models on our parallel dataset using **4-bit NF4 QLoRA** [11] (`bitsandbytes`, double quantization, `bf16` compute dtype) on a single consumer **NVIDIA RTX 3070 Ti (8GB VRAM)** GPU. Zero-shot screening on 19 pilot texts across four candidates (`Qwen2.5-1.5B-Instruct`, `Qwen2.5-3B-Instruct`, `Llama-3.2-3B-Instruct`, `gemma-2-2b-it`) confirmed that none simplify Azerbaijani effectively zero-shot (mostly copying source text or hallucinating rules). We select **`Qwen2.5-3B-Instruct`** as our primary model and **`Llama-3.2-3B-Instruct`** as our secondary comparison model. Fine-tuning uses LoRA (`r=16`, `α=32`, `dropout=0.05` on `q/k/v/o_proj`), `max_len=1024`, effective batch size 16 (`batch_size=1`, `grad_accum=16`), `lr=2e-4`, gradient checkpointing, deterministic greedy decoding (`do_sample=False`, seed 42), best-dev-loss checkpoint selection, and a concise level-conditioned prompt (`Mətni {səviyyə} səviyyəsi üçün sadələşdir:\n{mətn}`). Local models are evaluated on Benchmark-50 and the gold test set and reported as a percentage of frontier LLM quality (*"X% of GPT"*).

### E. Unified Evaluation Suite and Readability Level Classifier
All commercial and local models are evaluated through a single reproducible suite (`src/eval/`):
- **SARI (0–100):** Computed via EASSE/HF `evaluate` or an exact Xu et al. (2016) implementation reporting overall SARI plus `keep`, `add`, and `delete` sub-scores.
- **Multilingual BERTScore (0–100):** Computed with `xlm-roberta-base` against both the gold reference (`BS-ref`) and the complex source (`BS-src`, measuring semantic retention).
- **Azerbaijani Readability Indicators:** Because English readability formulas (e.g., FKGL) do not transfer directly to agglutinative Turkic languages, we compute domain-appropriate surface metrics: mean sentence length (words/sentence), mean syllables per word (leveraging Azerbaijani's one-to-one mapping between syllables and its 9 vowels: `a, ı, o, u, e, ə, i, ö, ü`), long-word ratio (percentage of words with ≥4 syllables), and word-level compression ratio.
- **Target-Level Classifier:** To quantify controllability (*"what percentage of outputs land in the requested level?"*), we train a 3-class readability classifier (`src/eval/level_classifier.py`) combining 9 standardized Azerbaijani readability/lexical features with character n-gram TF-IDF (3–5 grams, capturing agglutinative suffix complexity) and class-balanced Logistic Regression. On our initial split (`n=387` train / `n=48` test), combining readability and character n-grams improves test Macro-F1 from 51.08% (readability-only) to **62.61%** (64.58% accuracy). `[TBD: final accuracy on Leyla's textbook corpus_v1.jsonl and optional XLM-R comparison]`

---

## References (Key Citations)
[1] L. Martin et al., "Controllable Sentence Simplification," *LREC*, 2020.  
[2] H. Saggion et al., "Findings of the TSAR-2022 Shared Task on Multilingual Lexical Simplification," *TSAR @ EMNLP*, 2022.  
[3] F. Alva-Manchego et al., "Findings of the TSAR 2025 Shared Task on Readability-Controlled Text Simplification," *TSAR @ EMNLP*, 2025.  
[4] *Proceedings of the Joint Workshop on Readability and Text Simplification (READIxTSAR)*, LREC, 2026.  
[5] W. Xu et al., "Optimizing Statistical Machine Translation for Text Simplification," *TACL*, vol. 4, pp. 401–415, 2016.  
[6] F. Alva-Manchego et al., "EASSE: Easier Automatic Sentence Simplification Evaluation," *EMNLP-IJCNLP*, 2019.  
[7] T. Zhang et al., "BERTScore: Evaluating Text Generation with BERT," *ICLR*, 2020.  
[8] L. Martin et al., "MUSS: Multilingual Unsupervised Sentence Simplification by Mining Paraphrases," *ACL*, 2022.  
[9] M. J. Ryan, T. Naous, and W. Xu, "Revisiting non-English Text Simplification: A Unified Multilingual Benchmark," *ACL*, 2023.  
[10] T. Kew et al., "BLESS: Benchmarking Large Language Models on Sentence Simplification," *EMNLP*, 2023.  
[11] T. Dettmers et al., "QLoRA: Efficient Finetuning of Quantized LLMs," *NeurIPS*, 2023.  
[12] *Proceedings of the SIGTURK Workshop on Natural Language Processing for Turkic Languages*, ACL 2024 / EACL 2026.  
[13] "Open Foundation Models for Azerbaijani Language (DOLLMA / aLLMA)," *arXiv*, 2024.  
[14] "Automatic Lexical Simplification for Turkish," *arXiv:2201.05878*, 2022.  
[15] F. Bektaş, K. A. Dinç, and G. Eryiğit, "LLMs for Document-Level Text Simplification in Turkish," *UBMK / IEEE*, 2024.
