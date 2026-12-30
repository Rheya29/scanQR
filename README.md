# ScanSafe

## Smart QR Phishing Detection & URL Risk Analysis

ScanSafe is a cybersecurity web application that analyzes QR codes and detects potentially malicious or phishing URLs before users visit them.

QR codes can hide dangerous URLs behind a simple image, making it difficult to know where they will redirect. ScanSafe adds an extra layer of security by decoding the QR code, extracting its URL, analyzing the URL using machine learning and rule-based checks, and presenting an easy-to-understand security assessment.

---

## Features

### QR Code Image Scanning

* Upload QR code images from your device
* Supports PNG, JPG, and JPEG formats
* Drag-and-drop image upload
* Automatically detects and decodes QR codes
* Extracts the embedded URL before opening it

### Live Webcam Scanning

* Scan QR codes using a device webcam
* Extract and analyze the embedded URL
* Display the security analysis after scanning

### Hybrid Phishing Detection

ScanSafe combines two approaches for URL analysis:

* **Machine Learning**
* **Rule-Based Security Analysis**

The hybrid approach combines learned URL patterns with explicitly defined phishing indicators.

### Risk Score

The application generates a percentage-based risk score to help users understand the potential risk associated with a URL.

### Security Classification

URLs are classified into three categories:

* 🟢 **Safe**
* 🟡 **Suspicious**
* 🔴 **Phishing**

### Threat Indicators

ScanSafe analyzes several URL characteristics, including:

- Suspicious keywords
- IP addresses used as domains
- Missing HTTPS
- URL shorteners
- Suspicious domain structure
- Multiple subdomains
- Excessive numerical and special characters
- URL and domain length

### Security Recommendations

The result page provides recommendations based on the detected risk level and encourages users to exercise caution before entering sensitive information.

---

## How It Works

```text
                    QR Code
                       │
                       ▼
              ┌─────────────────┐
              │   QR Decoding   │
              └────────┬────────┘
                       │
                       ▼
                  Extract URL
                       │
                       ▼
             ┌─────────────────────┐
             │     URL Analysis    │
             └──────────┬──────────┘
                        │
               ┌────────┴────────┐
               │                 │
               ▼                 ▼
       Machine Learning     Rule-Based
           Analysis           Analysis
               │                 │
               └────────┬────────┘
                        │
                        ▼
                 Risk Calculation
                        │
                        ▼
                 Security Verdict
                        │
                        ▼
                    Scan Report
```

---

## Detection Process

### 1. QR Code Decoding

The application processes the uploaded QR image or webcam capture and attempts to decode the QR code.

If a QR code is successfully detected, its embedded URL is extracted.

If no QR code is detected, the user is notified and can try again.

### 2. URL Feature Extraction

The extracted URL is converted into security-related features.

Examples include:

* URL length
* HTTPS usage
* Number of dots
* Number of digits
* Special characters
* Presence of an IP address

These features are used by the machine learning component to identify potentially suspicious URL patterns.

### 3. Machine Learning Analysis

ScanSafe uses a **Random Forest Classifier** for URL classification.

The model is trained using phishing and legitimate URL data and learns patterns that help distinguish potentially malicious URLs from legitimate ones.

The ML component produces:

* Predicted class
* Prediction confidence

The ML prediction is combined with rule-based analysis rather than being used as the sole source of the final risk assessment.

### 4. Rule-Based Security Analysis

The rule-based component checks the URL for known suspicious characteristics.

Examples include:

- HTTP instead of HTTPS
- IP address in URL
- Suspicious keywords
- URL shortener usage
- Suspicious domain structure

Each detected indicator contributes to the overall risk assessment.

### 5. Risk Calculation

The detected URL characteristics and security indicators are used to calculate an overall risk score.

The final result is categorized as:

- **Safe**
- **Suspicious**
- **Phishing**

The result page also displays the factors contributing to the classification.

---

## Technology Stack

| Category         | Technologies                                  |
| ---------------- | --------------------------------------------- |
| Frontend         | HTML5, Tailwind CSS, JavaScript |
| Backend          | Python, Flask                                 |
| Machine Learning | Scikit-learn, Pandas, NumPy, Random Forest    |
| QR Processing    | OpenCV, Pyzbar                                |
| Development      | Visual Studio Code, Git, GitHub               |

---

## Screenshots

### Home Page

<img src="screenshots/home1.png" width="600">
<img src="screenshots/home2.png" width="600">
<img src="screenshots/home3.png" width="600">
<img src="screenshots/home4.png" width="600">
<img src="screenshots/home5.png" width="600">
<img src="screenshots/home6.png" width="600">

### Safe URL Analysis

<img src="screenshots/safe-result.png" width="400">

### Suspicious URL Analysis

<img src="screenshots/suspicious-result.png" width="400">

### Phishing URL Analysis

<img src="screenshots/phishing-result.png" width="400">

---
## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/JeanStephanie/ScanSafe.git
```

### 2. Navigate to the Project

```bash
cd ScanSafe
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Flask application:

```bash
python app.py
```

The application will run locally at:

```text
http://127.0.0.1:5000
```

Open the address in your browser to use ScanSafe.

---

## Limitations

- URL-based analysis cannot guarantee that a website is completely safe.
- Machine learning performance depends on the quality and coverage of the training dataset.
- Rule-based checks may produce false positives for some legitimate URLs.
- Webcam scanning depends on browser camera permissions and device hardware.

---

## Future Enhancements

- Real-time automatic QR detection through webcam
- URL reputation and threat intelligence APIs
- Domain age and WHOIS analysis
- Scan history and user authentication
- Cloud deployment and improved threat detection

---

## Disclaimer

ScanSafe is an educational cybersecurity project.

The results generated by ScanSafe should **not** be considered a guarantee that a website is completely safe or malicious.

Users should always exercise caution when opening unknown URLs and should avoid entering sensitive information on websites they do not trust.

---
