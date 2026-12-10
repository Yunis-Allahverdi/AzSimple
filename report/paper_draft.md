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
Because no public Azerbaijani simplification corpus exists, we build two complementary resources in a unified JSONL schema:
1. **Level-Calibrated Corpus (`corpus_v1.jsonl`):** Collected from Azerbaijani school textbooks (`e-derslik.edu.az` / `digital.edu.az`) mapped to the three target levels, supplemented with news and legislative texts (AzTC, LocalDoc). `[TBD: final document/sentence counts]`
2. **Parallel Simplification Dataset (`parallel_v1.jsonl`):** Complex passages from legislation, banking/finance, and news are simplified into all three levels using versioned prompts (`v4`/`v5`) with few-shot examples and explicit red-line rules across multiple LLMs (`gemini-3.1-flash-lite` and `[TBD: second model]`) to prevent single-model style overfitting.

Every generated output passes an automated **Azerbaijani rule-verification suite** (`src/checks.py`) that applies Azerbaijani-aware case folding (`İ → i`, `I → ı`) and flags: (1) missing numbers, (2) dropped protected legal terms (with morphological disambiguation for `-dək` so verbs such as *edək*/*gedək* do not trigger false positives), (3) unauthorized modal additions (*mütləq*, *heç vaxt*), (4) sentence-length violations, (5) markdown/citation artifacts, and (6) dropped attribution verbs.

To build a reliable **gold test set**, 300–500 generated examples are audited by five native Azerbaijani annotators (~60–100 items each, with ~30 double-annotated items to compute inter-annotator agreement) on four 1–5 Likert criteria (meaning preservation, simplicity, level appropriateness, fluency) plus a binary flag for dropped numbers or legal conditions.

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
