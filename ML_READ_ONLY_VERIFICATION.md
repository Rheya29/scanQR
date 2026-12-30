# ScanSafe – Read-Only Machine Learning Verification Report

**Date:** 2026-12-29  
**Scope:** Read-only verification of `model/phishing_model.pkl`, `utils/feature_extractor.py`, `utils/predictor.py`, and `train_model.py`. No source code was modified and the model was not retrained.

---

## 1. Model Inspection & Training Configuration

- **Model File:** `model/phishing_model.pkl` (4,996,457 bytes)
- **Loading Verification:** Loaded cleanly with `joblib.load("model/phishing_model.pkl")` under `scikit-learn==1.9.0` (Python 3.14.8, `venv`), with zero errors or version-mismatch warnings.
- **Model Class:** `sklearn.ensemble._forest.RandomForestClassifier`
- **Training Configuration (`model.get_params()`, matching `train_model.py`):**
  - `n_estimators`: `150`
  - `max_depth`: `15`
  - `min_samples_split`: `5`
  - `min_samples_leaf`: `2`
  - `class_weight`: `'balanced'`
  - `criterion`: `'gini'`
  - `max_features`: `'sqrt'`
  - `bootstrap`: `True`
  - `random_state`: `42`
  - `n_jobs`: `-1`
- **Preprocessing:** None (no `Pipeline`, `StandardScaler`, or encoder wrapper). Raw integer feature counts are passed directly to `RandomForestClassifier`.

---

## 2. Feature Extraction, Order, Data Types & Missing Values

- **Feature Extractor:** `utils/feature_extractor.py` -> `extract_features(url)`
- **Predictor:** `utils/predictor.py` -> `predict_url(url)` converts the returned dictionary into a 1-row `pandas.DataFrame([features])`.
- **Feature Count & Alignment:**
  - `model.n_features_in_` = `19`
  - `list(pd.DataFrame([extract_features(url)]).columns) == list(model.feature_names_in_)` evaluated to **`True`** (exact 19 feature names in exact order):
    1. `url_length` (`int64`)
    2. `https` (`int64`)
    3. `dot_count` (`int64`)
    4. `digit_count` (`int64`)
    5. `special_char_count` (`int64`)
    6. `contains_ip` (`int64`)
    7. `contains_at` (`int64`)
    8. `contains_hyphen` (`int64`)
    9. `subdomain_count` (`int64`)
    10. `uses_shortener` (`int64`)
    11. `slash_count` (`int64`)
    12. `question_count` (`int64`)
    13. `equal_count` (`int64`)
    14. `ampersand_count` (`int64`)
    15. `underscore_count` (`int64`)
    16. `percent_count` (`int64`)
    17. `domain_length` (`int64`)
    18. `path_length` (`int64`)
    19. `keyword_count` (`int64`)
- **Missing Values:** `df.isna().sum().sum()` = `0` (all 19 features are deterministic integers computed from string/URL parsing).

### Feature Importances (`model.feature_importances_`)

| Rank | Feature | Importance |
| :--- | :--- | :--- |
| 1 | `https` | `0.4383` |
| 2 | `path_length` | `0.2121` |
| 3 | `slash_count` | `0.1299` |
| 4 | `digit_count` | `0.0654` |
| 5 | `url_length` | `0.0513` |
| 6 | `special_char_count` | `0.0317` |
| 7 | `domain_length` | `0.0251` |
| 8 | `subdomain_count` | `0.0201` |
| 9 | `dot_count` | `0.0125` |
| 10 | `contains_hyphen` | `0.0102` |
| 11 | `keyword_count` | `0.0022` |
| 12 | `question_count` | `0.0008` |
| 13 | `equal_count` | `0.0003` |
| 14 | `uses_shortener` | `0.0001` |
| 15–19 | `contains_at`, `underscore_count`, `contains_ip`, `ampersand_count`, `percent_count` | `0.0000` |

---

## 3. Class Labels

- `model.classes_` = `[0, 1]`
- Per `train_model.py` and `utils/predictor.py`:
  - **`0` = Phishing** (`proba[0]`)
  - **`1` = Safe / Legitimate** (`proba[1]`)
- `predict_url(url)` maps `prediction == 1` -> `"Safe"`, else `"Phishing"`, and computes `confidence = round(max(probabilities) * 100)`.

---

## 4. Controlled URL Test Results

### 4.1 Legitimate URL Samples

*(Note: Testing these examples checks model behavior on known domains and is not a substitute for dataset-level accuracy evaluation.)*

| Test URL | Raw Class | `predict_url()` Output | `predict_proba` `[0:Phish, 1:Safe]` | Key Features (`dots`, `sub`, `path_len`, `slashes`) |
| :--- | :--- | :--- | :--- | :--- |
| `https://google.com` | `0` | `Phishing` (97%) | `[0.9718, 0.0282]` | `dots=1, sub=0, path_len=0, slashes=2` |
| `https://www.google.com` | `1` | `Safe` (98%) | `[0.0177, 0.9823]` | `dots=2, sub=1, path_len=0, slashes=2` |
| `https://github.com` | `0` | `Phishing` (97%) | `[0.9718, 0.0282]` | `dots=1, sub=0, path_len=0, slashes=2` |
| `https://www.github.com` | `1` | `Safe` (98%) | `[0.0177, 0.9823]` | `dots=2, sub=1, path_len=0, slashes=2` |
| `https://amazon.in` | `0` | `Phishing` (96%) | `[0.9588, 0.0412]` | `dots=1, sub=0, path_len=0, slashes=2` |
| `https://www.amazon.in` | `1` | `Safe` (98%) | `[0.0160, 0.9840]` | `dots=2, sub=1, path_len=0, slashes=2` |
| `https://wikipedia.org` | `0` | `Phishing` (97%) | `[0.9718, 0.0282]` | `dots=1, sub=0, path_len=0, slashes=2` |
| `https://www.wikipedia.org` | `1` | `Safe` (99%) | `[0.0117, 0.9883]` | `dots=2, sub=1, path_len=0, slashes=2` |
| `https://www.wikipedia.org/wiki/QR_code` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` | `dots=2, sub=1, path_len=13, slashes=4` |
| `https://www.microsoft.com` | `1` | `Safe` (99%) | `[0.0118, 0.9882]` | `dots=2, sub=1, path_len=0, slashes=2` |

### 4.2 Phishing / Malicious-Style URL Samples

| Test URL | Raw Class | `predict_url()` Output | `predict_proba` `[0:Phish, 1:Safe]` |
| :--- | :--- | :--- | :--- |
| `http://paypal-login-secure-update.xyz/login` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` |
| `http://192.168.0.1/login` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` |
| `https://bit.ly/3abcxyz` | `0` | `Phishing` (99%) | `[0.9946, 0.0054]` |
| `https://secure-login-paypal-account-update.xyz` | `0` | `Phishing` (79%) | `[0.7877, 0.2123]` |
| `http://verify-account-bank-login.tk/signin` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` |
| `http://user@evil-site.com/login?id=12345678` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` |
| `https://paypal-secure-confirm.gq/otp/verify` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` |
| `http://login-update-wallet.ml/confirm` | `0` | `Phishing` (100%) | `[1.0000, 0.0000]` |

---

## 5. Investigation of Incorrect Predictions

The model misclassified **5 out of 10** legitimate URLs as `Phishing` with 96%–100% confidence:
- Bare HTTPS domains without `www.` (`https://google.com`, `https://github.com`, `https://amazon.in`, `https://wikipedia.org`) were all predicted as `Phishing` (96%–97%).
- Adding `www.` to the exact same domains (`https://www.google.com`, `https://www.github.com`, `https://www.amazon.in`, `https://www.wikipedia.org`) flipped every prediction to `Safe` (98%–99%).
- Adding a standard path (`https://www.wikipedia.org/wiki/QR_code`) flipped the prediction back to `Phishing` (100%).

**Root Cause:**
1. **Dataset Structural Bias:** `train_model.py` trains on 100,000 sampled rows of `PhiUSIIL_Phishing_URL_Dataset.csv` using only lexical URL features. In that dataset, legitimate entries are predominantly root homepage URLs with `www.` (`subdomain_count == 1`, `dot_count == 2`, `path_length == 0`, `slash_count == 2`), while URLs without `www.` or with non-empty paths are heavily skewed toward class `0` (Phishing).
2. **Feature Importance Concentration:** Over **78%** of the Random Forest's split importance is concentrated in `https` (`0.4383`), `path_length` (`0.2121`), and `slash_count` (`0.1299`), whereas phishing-specific indicators (`contains_ip`: `0.0000`, `contains_at`: `0.0000`, `uses_shortener`: `0.0001`, `keyword_count`: `0.0022`) have negligible weight.

---

## 6. Dataset Availability & Evaluation Metrics Limitation

- **Original Dataset Missing:** `train_model.py` references `dataset/PhiUSIIL_Phishing_URL_Dataset.csv`, but no `dataset/` directory or `.csv` dataset file exists in the downloaded project folder.
- **Metrics Not Computed:** Because genuine ground-truth labels from a separate labelled test dataset are unavailable in the workspace, **accuracy, precision, recall, F1-score, and a confusion matrix cannot be computed or reported.**
