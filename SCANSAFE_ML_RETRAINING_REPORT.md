# ScanSafe – Machine Learning Retraining & Integration Report

**Date:** 2026-12-29  
**Project Directory:** `c:\Users\mrhey\Downloads\ScanSafe-main (2)\ScanSafe-main`  
**Local Server URL:** `http://127.0.0.1:5000`

---

## 1. Backups & Dataset Acquisition

- **Model Backup:** Original `model/phishing_model.pkl` backed up to `model/phishing_model.pkl.bak` before any modification.
- **Dataset Source:** Official UCI Machine Learning Repository – Dataset ID 967 (*PhiUSIIL Phishing URL Dataset*), downloaded from `https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip`.
- **Dataset Backup:** Original extracted CSV backed up to `dataset/PhiUSIIL_Phishing_URL_Dataset.csv.bak`.
- **Dataset Verification:**
  - Initial shape: **235,795 rows × 56 columns**
  - Nulls in `URL` or `label`: **0**
  - Exact duplicate URLs removed: **425**
  - Cleaned & deduplicated rows: **235,370** (`1` Legitimate: **134,850**; `0` Phishing: **100,520**)
  - **Dataset Structure Finding:** In PhiUSIIL, **134,850 / 134,850 (100%)** of legitimate URLs begin with `www.` and **0 / 134,850 (0%)** have a URL path (`path_length > 0`), whereas **60,427 / 100,945 (59.9%)** of phishing URLs have `path_length > 0`.

---

## 2. Feature Engineering & Pipeline Alignment

Updated `utils/feature_extractor.py` (`extract_features(url)`) and `utils/predictor.py` (`predict_url(url)`) so training and inference share the exact same **24-feature** definition and column order (`X[list(model.feature_names_in_)]`):

- **Fixed `www.` Structural Bias:** Added `_normalize_host()` and URL-level `www.` normalization so bare domains (e.g., `https://google.com`) and `www.` domains (e.g., `https://www.google.com`) produce identical `dot_count`, `subdomain_count`, `domain_length`, `url_length`, and `domain_entropy`.
- **Added 5 Lexical Security Features:**
  - `suspicious_tld` (high-risk TLDs: `xyz`, `tk`, `ml`, `ga`, `cf`, `gq`, `top`, `buzz`, `click`, `work`, `zip`, `mov`, `support`, `info`)
  - `url_entropy` (Shannon entropy of normalized URL)
  - `domain_entropy` (Shannon entropy of normalized domain)
  - `is_punycode` (`xn--` in netloc)
  - `has_nonstandard_port` (`parsed.port not in (None, 80, 443)`)

---

## 3. Domain-Grouped Training, Tuning & Hold-Out Evaluation

Updated `train_model.py` to prevent same-domain data leakage:
- **Splitting:** `GroupShuffleSplit(test_size=0.2, random_state=42)` grouped by registered domain (`157,351` unique domain groups).
  - Train size: **196,044** | Hold-out Test size: **39,326** | **Domain overlap between train and test: 0**
- **Cross-Validation Tuning:** 3-fold `StratifiedGroupKFold` over 4 `RandomForestClassifier` configurations:
  - `n_estimators=150, max_depth=15, min_samples_leaf=2, max_features='sqrt'` -> CV Macro-F1: **0.9945** (selected)
  - `n_estimators=200, max_depth=20, min_samples_leaf=2, max_features='sqrt'` -> CV Macro-F1: **0.9945**
  - `n_estimators=200, max_depth=None, min_samples_leaf=2, max_features='sqrt'` -> CV Macro-F1: **0.9945**
  - `n_estimators=200, max_depth=20, min_samples_leaf=5, max_features='sqrt'` -> CV Macro-F1: **0.9944**

### Domain-Disjoint Hold-Out Test Metrics (`n = 39,326`)

| Metric | Value |
| :--- | :--- |
| **Accuracy** | **99.49%** |
| **Precision (Legitimate = 1)** | **0.9933** |
| **Recall (Legitimate = 1)** | **0.9991** |
| **F1-score (Legitimate = 1)** | **0.9962** |
| **Macro F1-score** | **0.9942** |
| **ROC-AUC** | **0.9958** |
| **PR-AUC** | **0.9962** |

**Confusion Matrix** (rows = true `[0=Phish, 1=Legit]`, cols = predicted):
```text
[[12766   178]
 [   23 26359]]
```

---

## 4. Bare-Domain, Deep-Path & Controlled URL Evaluation

| Test URL | Expected | Retrained ML Prediction | `predict_proba` `[0:Phish, 1:Safe]` |
| :--- | :--- | :--- | :--- |
| `https://google.com` | Safe | **Safe (99%)** | `[0.0072, 0.9928]` |
| `https://www.google.com` | Safe | **Safe (99%)** | `[0.0072, 0.9928]` |
| `https://github.com` | Safe | **Safe (99%)** | `[0.0130, 0.9870]` |
| `https://www.github.com` | Safe | **Safe (99%)** | `[0.0130, 0.9870]` |
| `https://amazon.in` | Safe | **Safe (99%)** | `[0.0067, 0.9933]` |
| `https://www.amazon.in` | Safe | **Safe (99%)** | `[0.0067, 0.9933]` |
| `https://wikipedia.org` | Safe | **Safe (99%)** | `[0.0125, 0.9875]` |
| `https://www.wikipedia.org` | Safe | **Safe (99%)** | `[0.0125, 0.9875]` |
| `https://www.microsoft.com` | Safe | **Safe (99%)** | `[0.0059, 0.9941]` |
| `https://www.wikipedia.org/wiki/QR_code` | Safe (Deep Path) | **Phishing (99%)** | `[0.9936, 0.0064]` |
| `http://paypal-login-secure-update.xyz/login` | Phishing | **Phishing (100%)** | `[1.0000, 0.0000]` |
| `http://192.168.0.1/login` | Phishing | **Phishing (100%)** | `[0.9964, 0.0036]` |
| `https://bit.ly/3abcxyz` | Phishing | **Phishing (99%)** | `[0.9936, 0.0064]` |
| `https://secure-login-paypal-account-update.xyz` | Phishing | **Phishing (54%)** | `[0.5433, 0.4567]` |
| `http://verify-account-bank-login.tk/signin` | Phishing | **Phishing (100%)** | `[1.0000, 0.0000]` |
| `http://user@evil-site.com/login?id=12345678` | Phishing | **Phishing (100%)** | `[1.0000, 0.0000]` |
| `https://paypal-secure-confirm.gq/otp/verify` | Phishing | **Phishing (100%)** | `[1.0000, 0.0000]` |
| `http://login-update-wallet.ml/confirm` | Phishing | **Phishing (100%)** | `[1.0000, 0.0000]` |

**Remaining Dataset Limitation (Deep-Path URLs):**  
While the `www.` structural bias is completely resolved (all bare domains and `www.` domains now score identically at 99% `Safe`), deep-path legitimate URLs such as `https://www.wikipedia.org/wiki/QR_code` still trigger `Phishing` in the ML model because **0 out of 134,850** legitimate URLs in PhiUSIIL have a URL path (`path_length > 0`). Resolving this without fabricating data requires supplementing training with a genuine labelled deep-path legitimate URL corpus.

---

## 5. Frontend Integration & End-to-End Retest

- **Result Page Update (`templates/result.html`):** Added a separate **Machine Learning Model (Random Forest)** panel displaying `ml_prediction` (`Safe`/`Phishing`) and `confidence` (`% ML Confidence`), while keeping the **Rule-Based Risk Score** (`risk_score%`, `prediction`, and `Threat Indicators`) distinctly labeled above it.
- **Files Modified:**
  - `utils/feature_extractor.py`
  - `utils/predictor.py`
  - `train_model.py`
  - `templates/result.html`
  - `model/phishing_model.pkl` (retrained; original backed up to `model/phishing_model.pkl.bak`)
- **End-to-End Workflow Retest (`http://127.0.0.1:5000`):** Verified `GET /`, `POST /scan` (`safe_qr.png`, `suspicious_qr.png`, `phishing_qr.png`), `POST /analyze-url`, and `GET /webcam-result` after restarting Flask with the retrained model.
