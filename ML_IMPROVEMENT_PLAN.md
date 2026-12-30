# ScanSafe – Machine Learning Improvement & Retraining Plan

**Status:** Proposal / Awaiting User Approval (No datasets downloaded, no code modified, no models retrained)  
**Target Model:** `model/phishing_model.pkl` (`RandomForestClassifier` in `train_model.py`)  
**Feature Pipeline:** `utils/feature_extractor.py` (19 lexical URL features)

---

## 1. Investigation of the Missing `PhiUSIIL_Phishing_URL_Dataset.csv`

- **Current State:** `train_model.py` (line 20) expects `dataset/PhiUSIIL_Phishing_URL_Dataset.csv`, which is absent from the downloaded GitHub repository (`Test-Path "dataset"` is `False`). Large CSV datasets are commonly omitted from GitHub repositories due to Git file-size limits.
- **Original Legitimate Source:** **UCI Machine Learning Repository – Dataset ID 967 (*PhiUSIIL Phishing URL Dataset*)** (Prasad & Chandra).
  - **Availability:** Publicly downloadable from the UCI ML Repository (`https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset`) or programmatically via the official `ucimlrepo` Python package (`fetch_ucirepo(id=967)`).
  - **Size & Class Distribution:** **235,795** instances total — **134,850** legitimate (`1`, ~57.19%) and **100,945** phishing (`0`, ~42.81%), with **0** missing values.
  - **Columns:** 55–56 columns (including `URL`, `Domain`, `TLD`, `Title`, 50+ URL/HTML features, and target `label`). `train_model.py` reads only `["URL", "label"]`.

---

## 2. Alternative Publicly Available Labelled Phishing URL Datasets

If supplementary or cross-dataset evaluation data is needed alongside PhiUSIIL:

1. **Tranco + PhishTank (Curated Live/Recent Pairing):**
   - **Tranco** (`tranco-list.eu`): Research-grade meta-ranking of top legitimate domains (combines Alexa, Cisco Umbrella, Majestic, etc.).
   - **PhishTank** (`phishtank.org`): Community-verified feed of live phishing URLs.
   - **Note:** Tranco provides root domains (e.g., `google.com`); combining them with `https://`, `https://www.`, and common legitimate paths solves the bare-domain/path bias observed in PhiUSIIL.
2. **ISCX-URL2016 (Canadian Institute for Cybersecurity):**
   - Multi-class corpus (*Benign, Phishing, Malware, Spam, Defacement*) containing raw URL strings. Useful for historical benchmarking, though temporal drift (2016 URLs) makes it less suitable as a primary training set for 2026 threats.
3. **Kaggle Aggregated Malicious/Phishing URL Datasets:**
   - Pre-packaged CSVs (often combining ISCX-URL2016, PhishTank, and Tranco/Alexa). Convenient, but require strict deduplication and leakage checks before use.
4. **Mendeley Data Peer-Reviewed Phishing URL Datasets:**
   - Supplementary CSVs tied to published cybersecurity papers (2024–2026), often containing raw URLs with binary `Benign`/`Phishing` labels.

---

## 3. Dataset Comparison

| Dataset | Size | Labels | Feature Format | Temporal Relevance | Suitability for ScanSafe |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **PhiUSIIL (UCI ID 967)** | 235,795 URLs | Binary (`1`=Legit, `0`=Phish) | Raw `URL` + 54 pre-computed URL/HTML features | Modern (2023–2024) | **High** (native match for `train_model.py`, but requires bare-domain & path augmentation to fix `www.` shortcut bias) |
| **Tranco + PhishTank** | Configurable (e.g., 50k–200k+) | Binary (Tranco=Legit, PhishTank=Phish) | Raw domains/URLs | **Current (continuously updated)** | **Very High** for both training augmentation and independent out-of-distribution testing |
| **ISCX-URL2016** | ~35k–114k URLs | Multi-class (can map Benign vs Phishing) | Raw URLs + lexical features | Stale (2016) | **Low–Medium** (historical baseline only; outdated URL patterns) |
| **Kaggle Malicious URLs** | Varies (10k–650k) | Binary or Multi-class | Usually raw `url` + `type` | Mixed | **Medium** (requires heavy deduplication and label verification) |
| **Mendeley Data Phishing Sets** | Varies (10k–100k+) | Typically Binary | Raw URLs + 20–70 engineered features | Modern (2024–2026) | **High** as an independent external validation/test set |

---

## 4. Compatibility with ScanSafe's 19-Feature Extraction Pipeline

- `utils/feature_extractor.py` (`extract_features(url)`) requires **only** a raw `URL` string and computes all 19 integer features (`url_length`, `https`, `dot_count`, `digit_count`, `special_char_count`, `contains_ip`, `contains_at`, `contains_hyphen`, `subdomain_count`, `uses_shortener`, `slash_count`, `question_count`, `equal_count`, `ampersand_count`, `underscore_count`, `percent_count`, `domain_length`, `path_length`, `keyword_count`).
- **Important:** Pre-computed HTML/webpage features inside PhiUSIIL (such as `URLSimilarityIndex`, `HasTitle`, `LineOfCode`) are **not** used by ScanSafe's `extract_features(url)` because ScanSafe analyzes QR-decoded URLs *before* visiting the webpage.
- Therefore, **any** dataset containing raw `URL` strings and binary/mappable labels (`0`/`1`) is 100% compatible with ScanSafe's pipeline; datasets containing only pre-computed features without raw URLs are **not** compatible.

---

## 5. Data Leakage & Class Imbalance Risks

1. **Domain-Level Data Leakage:**
   - `train_model.py` currently uses `train_test_split(..., stratify=y)` at the row level. If multiple URLs from the same domain appear in both train and test splits, the Random Forest memorizes domain-specific lengths/dot counts and produces artificially inflated test accuracy.
   - **Fix:** Deduplicate exact URLs and split using **`StratifiedGroupKFold` / `GroupShuffleSplit` grouped by registered domain**.
2. **Structural Collection Bias (Shortcut Learning):**
   - Our read-only verification proved the current model relies on `https` (43.8%), `path_length` (21.2%), and `slash_count` (13.0%) as shortcuts, misclassifying bare HTTPS domains (`https://google.com`) and path-bearing legitimate URLs (`https://www.wikipedia.org/wiki/QR_code`) as `Phishing`.
   - **Fix:** Normalize or augment legitimate URLs during training to include bare domains (`https://domain.tld`), `www.` domains (`https://www.domain.tld`), and legitimate path-bearing URLs.
3. **Class Imbalance:**
   - PhiUSIIL has a mild imbalance (~57.2% legitimate vs ~42.8% phishing). If augmented with external sources (e.g., Tranco + PhishTank), class proportions must remain balanced or weighted (`class_weight="balanced"`), and evaluation must use **PR-AUC, F1-score, and per-class Recall/Precision** rather than accuracy alone.

---

## 6. Recommended Training, Feature & Evaluation Improvements

### 6.1 Feature Engineering Improvements (Preserving QR-Only Pre-Visit Safety)
- **Strip `www.` before structural domain counts** (or treat `www.` uniformly) so `google.com` and `www.google.com` do not produce different `dot_count` / `subdomain_count` / `domain_length` values.
- **Add high-signal lexical features** currently missing from `feature_extractor.py` (which already exist in `risk_calculator.py`!):
  - `suspicious_tld` (binary indicator for high-risk TLDs like `.xyz`, `.tk`, `.ml`, `.ga`, `.cf`, `.gq`, `.top`, `.buzz`, `.click`, `.work`)
  - `shannon_entropy` of domain/URL (detects randomized phishing/DGA strings)
  - `punycode_flag` (`xn--` homograph detection)
  - `has_port` (non-standard port in netloc)
- **Verify `ipaddress` / `is_ip_address` handling** when ports are present (e.g., `192.168.0.1:8080`).

### 6.2 Training & Independent Testing Strategy
1. **Primary Training Pool:** PhiUSIIL (full 235,795 rows, deduplicated) + curated legitimate bare-domain & path-bearing URLs (from Tranco) + recent PhishTank phishing URLs.
2. **Train / Validation / Test Split:**
   - **80% Train/CV** (5-fold `StratifiedGroupKFold` grouped by registered domain for hyperparameter tuning).
   - **20% Hold-out Test Set** (domain-disjoint from training).
   - **Independent External Test Set:** Separate out-of-distribution test set (e.g., Mendeley phishing corpus or freshly sampled Tranco + PhishTank URLs + a dedicated legitimate bare-domain & deep-path slice) to measure real-world generalization and false-positive rate.

### 6.3 Evaluation Metrics Plan
Every candidate model will be evaluated on both the domain-disjoint hold-out test set and the independent external test set using:
- **Accuracy**
- **Precision** (per-class and macro/weighted)
- **Recall** (per-class, especially Phishing Recall / False Negative Rate)
- **F1-score** (per-class and macro)
- **Confusion Matrix** (`TN, FP, FN, TP`)
- **ROC-AUC & PR-AUC**
- **Legitimate Bare-Domain & Deep-Path False Positive Rate (FPR)** slice check

---

## 7. Step-by-Step Retraining Plan (Upon Approval)

1. **Acquire & Verify Dataset:** Download `PhiUSIIL_Phishing_URL_Dataset.csv` from UCI (ID 967) into `dataset/` (and optionally supplementary Tranco/PhishTank validation data), verifying row counts, schema, and zero label corruption.
2. **Clean & Deduplicate:** Remove duplicate URLs, normalize schemes, and extract registered domains for group-aware splitting.
3. **Update Feature Extractor & Pipeline:** Refine `utils/feature_extractor.py` (fixing `www.` bias and adding high-signal lexical features) and update `train_model.py` to use `StratifiedGroupKFold` + domain-disjoint hold-out testing.
4. **Retrain & Tune `RandomForestClassifier`:** Tune `n_estimators`, `max_depth`, `min_samples_leaf`, and `max_features` via cross-validation optimizing F1 / PR-AUC.
5. **Evaluate & Report:** Generate full metrics (Accuracy, Precision, Recall, F1-score, Confusion Matrix, ROC-AUC) on the hold-out and independent test sets, and verify controlled URLs (`google.com`, `github.com`, `amazon.in`, `wikipedia.org`, and phishing/shortener URLs).
6. **Persist Model & Optionally Surface ML Prediction in UI:** Save the retrained `model/phishing_model.pkl` and, if approved, surface `ml_prediction` and `confidence` cleanly alongside the rule-based risk score in `templates/result.html`.

---

**Awaiting your approval before downloading any dataset, modifying code, or retraining the model.**
