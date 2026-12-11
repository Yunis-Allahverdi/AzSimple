# AI Academy Final Exam — ML + DL (13 December 2026)

## Format
- Date: Sunday, 13 December 2026 · Duration: 2 hours · two sessions (group session TBA)
- 50 MCQ (A/B/C/D): 25 Machine Learning + 25 Deep Learning
- Scope: ML module fully (Weeks 1–6) + DL Weeks 1–7 (Week 7 included; Week 8+ NOT included)
- Mock A / Mock B: 60 Q each (30 ML + 30 DL), DL Weeks 1–6 only, 1 pt each, no negative marking
- ~40% of mock questions are short calculations; the rest are concept/interpretation questions ("which conclusion is justified", "what is the safest interpretation")
- Week 7 DL (policy gradients, alignment, RAG) is NOT covered by either mock → needs extra practice

---

## Machine Learning (Weeks 1–6) — Umid Suleymanov, Group M201

### Week 1 — Intro & ML landscape
- Supervised vs unsupervised; regression vs classification
- k-NN (majority vote, distance weighting, feature scaling, choice of k)
- Train / validation / test, cross-validation, test set used once at the end
- Underfitting vs overfitting (train vs validation error patterns)
- Metrics: accuracy, precision, recall, F1, MSE/MAE
- Mock calc types: k-NN vote, precision = TP/(TP+FP), recall = TP/(TP+FN), MSE

### Week 2 — Supervised learning I
- Linear regression (prediction, MSE, gradient)
- Regularization (L1/L2, effect of penalty strength, under/overfitting) & hyperparameter tuning
- Logistic regression (probability, threshold) vs Naive Bayes (conditional independence given class)
- Mock calc types: ŷ = b + wx, threshold counting, penalized objective comparison, dL/dw for squared loss

### Week 3 — Data preparation
- Data cleaning, imputation (fit on training fold only), leakage
- Feature engineering, encoding (one-hot vs ordinal), scaling (standard z-score, min-max)
- Imbalanced datasets: SMOTE inside CV folds on training only, class weights, accuracy paradox, threshold moving
- Mock calc types: z = (x − μ)/σ, min-max = (x − min)/(max − min), accuracy vs recall on imbalanced data

### Week 4 — SVM & tree methods
- Soft-margin SVM, role of C (large C → penalize violations; small C → more regularization), kernels
- Decision trees: Gini impurity 1 − Σp², entropy, depth vs overfitting
- Random forests & bagging: bootstrap + random feature subsets → decorrelated trees
- Mock calc types: Gini of a node

### Week 5 — Ensembles, explainability, dimensionality reduction
- Gradient boosting (squared error residual = target − prediction)
- Explainability: feature importance (not causal), LIME (local approximation), SHAP, error analysis
- PCA (maximizes projected variance, explained variance ratio, fit on train only), t-SNE (local structure, gaps/axes not meaningful)
- Mock calc types: boosting residual, cumulative explained variance

### Week 6 — Unsupervised learning & review
- KDE (bandwidth: large → smooth, small → spiky)
- GMM & EM (E-step = responsibilities, M-step = update parameters; soft assignment)
- k-means (assignment to nearest center, center = mean), hierarchical clustering (single/complete/average linkage)
- DBSCAN (core / border / noise, MinPts, ε; non-spherical clusters)
- Mock calc types: k-means center, nearest center, single/complete linkage distance, DBSCAN point type

---

## Deep Learning (Weeks 1–7)

### Week 1 — Neural-network foundations
- Why DL; MLP; stacked linear layers without activation = one affine map
- Activations (ReLU, sigmoid, tanh, derivatives), initialisation
- Cross-entropy loss (−log p_true)
- Mock calc types: ReLU output/derivative, cross-entropy comparison

### Week 2 — Backprop, optimisation, regularisation
- Computational graphs, chain rule
- Gradient descent update w ← w − η·∂L/∂w, learning rate effects, mini-batch gradient averaging, momentum/Adam
- Regularisation: weight decay, inverted dropout (divide kept units by keep prob; no scaling at eval), batch norm, early stopping (keep best-validation checkpoint)
- Mock calc types: chain rule, GD update, dropout scaling, mean of batch gradients

### Week 3 — CNNs, architectures, vision tasks
- Convolution output size: ⌊(N + 2P − D(K−1) − 1)/S⌋ + 1; parameters = (K·K·C_in + 1)·C_out; pooling
- CNN architectures (VGG, ResNet…), transfer learning (freeze backbone vs fine-tune, replace head)
- Object detection (IoU, precision/recall, NMS, mAP) and segmentation (semantic vs instance)
- Mock calc types: conv output size, conv params, max-pool, IoU

### Week 4 — Pose, domain shift, text
- Keypoint detection / pose estimation (heatmaps)
- Domain shift, self-supervised / contrastive learning (positive pairs = two augmentations of same image)
- Text representations: tokenization (subword/BPE), embeddings, word2vec
- Mock calc types: none heavy — concept questions

### Week 5 — Sequence models, attention, Transformer
- RNN hidden state, vanishing gradients; LSTM gates (c_new = f·c_old + i·c̃), GRU
- Seq2seq, teacher forcing, exposure bias; attention (weighted sum of values)
- Transformer: self-attention, scaled dot product, softmax shift invariance, positional encoding, causal mask
- Mock calc types: LSTM cell update, attention output, sequence probability (product of token probs)

### Week 6 — Language models & value-based RL
- BERT (bidirectional encoder, MLM: 15% selected, 80/10/10)
- GPT (decoder-only, next-token distribution conditioned on prefix), decoding, fine-tuning, LoRA (params = r·(d_in + d_out))
- RL I: returns with discount, Q-learning target r + γ·max Q', update Q ← Q + α(target − Q), terminal target = r, DQN, experience replay, target network
- Mock calc types: BERT mask count, LoRA params, discounted return, Q-learning target/update

### Week 7 — Policy gradients, alignment, retrieval (NOT in mocks)
- RL II: policy gradient / REINFORCE, baseline & advantage, actor-critic, PPO (clipping)
- Alignment & responsible AI: SFT → reward model → RLHF (PPO with KL penalty), DPO, bias/fairness, hallucination, safety
- Retrieval-augmented generation: chunking, embeddings, vector search, cosine similarity, top-k retrieval, re-ranking, grounding, evaluation (recall@k, faithfulness)
