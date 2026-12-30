# ScanSafe – Backend URL Processing & ML Prediction Verification Report

**Date:** 2026-12-29  
**Project Directory:** `c:\Users\mrhey\Downloads\ScanSafe-main (2)\ScanSafe-main`  
**Local Server URL:** `http://127.0.0.1:5000`  
**Python Environment:** `venv` (Python 3.14.8, all 26 packages from `requirements.txt` installed)

---

## Executive Summary

- **Installation & Runtime:** The existing ScanSafe project runs cleanly on Windows using Python 3.14.8 in `venv`, with OpenCV `5.0.0`, Pyzbar `0.1.9`, Flask `3.1.3`, and scikit-learn `1.9.0` all working without modification.
- **Backend URL Processing:** Both QR image upload (`POST /scan`) and webcam URL analysis (`POST /analyze-url`) communicate with the Flask backend and return `HTTP 200` with the exact decoded URL.
- **ML Prediction Pipeline:** `model/phishing_model.pkl` (`RandomForestClassifier`) is loaded once at startup and receives the 19 extracted URL features from `utils/feature_extractor.py`. **However**, `templates/result.html` only renders the rule-based verdict (`prediction`, `risk_score`, `reasons` from `utils/risk_calculator.py`) and **does not display** `ml_prediction` or `confidence` from `predict_url()`, even though `app.py` passes them to the template.
- **Model Reliability & Dataset:** The training dataset (`dataset/PhiUSIIL_Phishing_URL_Dataset.csv` referenced in `train_model.py`) is **not included** in the downloaded repository. Therefore, accuracy, precision, recall, F1-score, and a confusion matrix against ground-truth labels cannot be computed or verified. On controlled URLs, the pre-trained ML model exhibited strong bias toward `www.` / dot count (predicting `Phishing` at 97% confidence for `https://google.com`, but `Safe` at 98% confidence for `https://www.google.com`).

---

## Part 1: Backend URL Processing Verification

### 1.1 Frontend Submission Flow

ScanSafe has two submission paths in `templates/index.html` and `static/js/main.js`:

1. **QR Image Upload (`#uploadForm`):**
   - `static/js/main.js` handles file selection (`#qrFile`) and drag-and-drop (`#dropZone`), populating `#qrFile.files` via `DataTransfer` and disabling `#analyzeBtn` on submit.
   - The HTML form (`<form action="/scan" method="POST" enctype="multipart/form-data" id="uploadForm">`) submits the image directly to `POST /scan`.
   - The Flask backend (`app.py`, `scan()`) saves the uploaded file to `static/uploads/`, decodes the QR code on the server using `utils/decoder.py` (`cv2.QRCodeDetector().detectAndDecode()`), and returns rendered `result.html`.

2. **Live Webcam Scanner (`analyzeURL(decodedURL)` in `templates/index.html`):**
   - Uses `Html5Qrcode` (`html5-qrcode` CDN) to decode QR codes client-side in the browser.
   - Sends the decoded string via `fetch("/analyze-url", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url: decodedURL }) })`.
   - On `{ success: true, redirect: "/webcam-result" }`, redirects the browser to `GET /webcam-result`, which renders `result.html` from `app.config["LAST_SCAN"]`.

### 1.2 API Endpoint & Response Verification

| Flow | API Endpoint | HTTP Method | Request Payload Format | Extracted / Sent URL | Backend Response | Communication Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| QR Image Upload (Safe) | `/scan` | `POST` | `multipart/form-data` (`qr_image`: `safe_qr.png`) | `https://google.com` | `HTTP 200` (`result.html` with `Extracted URL: https://google.com`, `Safe`, `0%`) | Succeeded |
| QR Image Upload (Suspicious) | `/scan` | `POST` | `multipart/form-data` (`qr_image`: `suspicious_qr.png`) | `https://bit.ly/3abcxyz` | `HTTP 200` (`result.html` with `Extracted URL: https://bit.ly/3abcxyz`, `Suspicious`, `35%`) | Succeeded |
| QR Image Upload (Phishing) | `/scan` | `POST` | `multipart/form-data` (`qr_image`: `phishing_qr.png`) | `http://paypal-login-secure-update.xyz/login` | `HTTP 200` (`result.html` with `Extracted URL: http://paypal-login-secure-update.xyz/login`, `Phishing`, `80%`) | Succeeded |
| Webcam URL Analysis | `/analyze-url` | `POST` | `application/json` (`{"url": "http://paypal-login-secure-update.xyz/login"}`) | `http://paypal-login-secure-update.xyz/login` | `HTTP 200` (`{"redirect": "/webcam-result", "success": true}`) | Succeeded |

### 1.3 Supporting Logs & Browser Evidence

- **Chrome Browser Test (`http://127.0.0.1:5000`):**
  - Home page loaded cleanly (`HTTP 200`, title `ScanSafe | Smart QR Phishing Detection`).
  - Uploading `safe_qr.png` navigated to `http://127.0.0.1:5000/scan` (title `ScanSafe | Scan Result`), displaying:
    - **Extracted URL:** `https://google.com`
    - **Verdict:** `Safe`
    - **Risk Score:** `0%`
    - **Threat Indicators:** `No obvious phishing indicators detected.`
  - Clicking `#startCamera` initialized the browser camera stream (`"Starting camera..."` -> `"Scanning... Point your QR code at the camera."`).
- **Flask Backend Terminal Logs (Werkzeug):**
  ```text
   * Serving Flask app 'app'
   * Debug mode: on
   * Running on http://127.0.0.1:5000
  127.0.0.1 - - [29/Dec/2026 10:39:41] "POST /scan HTTP/1.1" 200 -
  127.0.0.1 - - [29/Dec/2026 10:39:41] "GET /static/uploads/safe_qr.png HTTP/1.1" 200 -
  ```

---

## Part 2: Machine Learning Prediction Verification

### 2.1 Model & Algorithm Details

- **Model File:** `model/phishing_model.pkl` (4,996,457 bytes, loaded via `joblib.load("model/phishing_model.pkl")` in `utils/predictor.py`)
- **Algorithm:** `sklearn.ensemble._forest.RandomForestClassifier`
- **Hyperparameters (verified from loaded model):**
  - `n_estimators=150`, `max_depth=15`, `min_samples_split=5`, `min_samples_leaf=2`, `class_weight='balanced'`, `criterion='gini'`, `max_features='sqrt'`, `random_state=42`
- **Classes:** `[0, 1]` where `0 = Phishing`, `1 = Safe` (Legitimate)

### 2.2 Feature Extraction Verification

`utils/feature_extractor.py` (`extract_features(url)`) extracts 19 features and passes them as a `pandas.DataFrame` to `model.predict(X)` and `model.predict_proba(X)`:

```text
['url_length', 'https', 'dot_count', 'digit_count', 'special_char_count',
 'contains_ip', 'contains_at', 'contains_hyphen', 'subdomain_count',
 'uses_shortener', 'slash_count', 'question_count', 'equal_count',
 'ampersand_count', 'underscore_count', 'percent_count', 'domain_length',
 'path_length', 'keyword_count']
```

Inspected `model.feature_names_in_` on `model/phishing_model.pkl`: the trained model expects the **exact same 19 feature names in the exact same order**.

### 2.3 Controlled URL Prediction Comparison (ML Model vs. Rule-Based Displayed Result)

`app.py` calls both `ml_prediction, confidence = predict_url(decoded_url)` and `prediction, risk_score, reasons = calculate_risk(decoded_url)`. **However, `templates/result.html` only renders `prediction`, `risk_score`, and `reasons` (the rule-based output) and never displays `ml_prediction` or `confidence`.**

| Controlled Test URL | Expected Category | ML Model (`predict_url`) | Displayed UI Verdict (`calculate_risk`) | Risk Score | ML vs. Displayed Match? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `https://google.com` | Safe | `Phishing` (97%) | `Safe` | `0%` | **Mismatch** (ML false positive) |
| `https://www.google.com` | Safe | `Safe` (98%) | `Safe` | `0%` | Match |
| `https://www.wikipedia.org/wiki/QR_code` | Safe | `Phishing` (100%) | `Safe` | `0%` | **Mismatch** (ML false positive) |
| `https://github.com` | Safe | `Phishing` (97%) | `Safe` | `0%` | **Mismatch** (ML false positive) |
| `https://amazon.in` | Safe | `Phishing` (96%) | `Safe` | `0%` | **Mismatch** (ML false positive) |
| `https://bit.ly/3abcxyz` | Suspicious | `Phishing` (99%) | `Suspicious` | `35%` | Binary ML (`Phishing`) vs 3-class rule (`Suspicious`) |
| `https://secure-login-paypal-account-update.xyz` | Suspicious / Phishing | `Phishing` (79%) | `Suspicious` | `60%` | Binary ML (`Phishing`) vs 3-class rule (`Suspicious`) |
| `http://paypal-login-secure-update.xyz/login` | Phishing | `Phishing` (100%) | `Phishing` | `80%` | Match |
| `http://192.168.0.1/login` | Phishing | `Phishing` (100%) | `Phishing` | `70%` | Match |

---

## Part 3: Prediction Reliability & Dataset Availability

1. **Dataset Availability:** `train_model.py` references `dataset/PhiUSIIL_Phishing_URL_Dataset.csv`, but the `dataset/` directory is **not present** in the downloaded repository (`Test-Path "dataset"` returned `False`).
2. **Feature Consistency:** The 19 features in `utils/feature_extractor.py` match `model.feature_names_in_` on `model/phishing_model.pkl` identically, confirming the model was trained using the same feature extractor currently used at inference time.
3. **Evaluation Metrics:** Because the ground-truth dataset and labels are unavailable in the workspace, **accuracy, precision, recall, F1-score, and a confusion matrix on a separate test dataset cannot be computed or verified.**
4. **Observed Reliability Limitation:** As shown in Section 2.3, the pre-trained Random Forest model frequently misclassifies legitimate URLs without `www.` or with URL paths (e.g., `https://google.com`, `https://github.com`, `https://www.wikipedia.org/wiki/QR_code`) as `Phishing` with 96%–100% confidence. Consequently, the model's standalone predictions are **not reliable** on general URLs, even though the UI currently masks this by displaying the rule-based `calculate_risk()` verdict.

---

## Issues Found (No Functional Modifications Made)

1. **`ml_prediction` and `confidence` unused in UI:** `app.py` computes `ml_prediction, confidence = predict_url(decoded_url)` and passes them to `templates/result.html`, but `result.html` does not render either variable.
2. **ML Model False Positives on Legitimate URLs:** `model/phishing_model.pkl` predicts `Phishing` for `https://google.com` (97%), `https://github.com` (97%), `https://amazon.in` (96%), and `https://www.wikipedia.org/wiki/QR_code` (100%).
3. **Missing Dataset:** `dataset/PhiUSIIL_Phishing_URL_Dataset.csv` is not included in the repository, preventing independent test-set evaluation.
4. **Broken Test Script (`tests/test_predictor.py`):** Imports `analyze_url` from `utils.predictor`, whereas `utils/predictor.py` only defines `predict_url`.
5. **Dead Code in `app.py`:** `analyze_url()` (lines 215–242) contains unreachable duplicate code after `return { "success": True, "redirect": url_for("webcam_result") }`.
