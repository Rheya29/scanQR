import re
from urllib.parse import urlparse

SUSPICIOUS_TLDS = {
    "xyz",
    "tk",
    "ml",
    "ga",
    "cf",
    "gq",
    "top",
    "buzz",
    "click",
    "work"
}

SUSPICIOUS_KEYWORDS = [
   "login",
    "verify",
    "secure",
    "account",
    "update",
    "bank",
    "paypal",
    "signin",
    "password",
    "wallet",
    "confirm",
    "payment",
    "otp",
    "reward",
    "offer",
    "gift",
    "claim",
    "free",
    "bonus",
    "win",
    "prize"
]

SHORTENERS = [
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "ow.ly",
    "buff.ly",
    "cutt.ly",
    "rebrand.ly"
]


def calculate_risk(url):

    parsed = urlparse(url)

    domain = parsed.netloc.lower()

    path = parsed.path.lower()

    score = 0

    reasons = []

    # -------------------------
    # HTTPS
    # -------------------------

    if parsed.scheme != "https":
        score += 20
        reasons.append("Website does not use HTTPS.")

    # -------------------------
    # IP Address
    # -------------------------

    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", domain):
        score += 30
        reasons.append("URL contains an IP address.")

    # -------------------------
    # URL Shortener
    # -------------------------

    if any(short in domain for short in SHORTENERS):
        score += 35
        reasons.append("URL uses a shortening service.")

    # -------------------------
    # Suspicious Keywords
    # -------------------------

    keyword_hits = 0

    for word in SUSPICIOUS_KEYWORDS:

        if word in url.lower():
            keyword_hits += 1

    if keyword_hits:

        score += min(keyword_hits * 10, 30)

        reasons.append(
            f"Contains {keyword_hits} suspicious keyword(s)."
        )

    # -------------------------
    # Hyphen
    # -------------------------

    if "-" in domain:

        score += 10

        reasons.append("Hyphen detected in domain.")

    # -------------------------
    # Too Many Subdomains
    # -------------------------

    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", domain):
        if domain.count(".") >= 3:
            score += 10
            reasons.append("Multiple subdomains detected.")

    # -------------------------
    # URL Length
    # -------------------------

    if len(url) > 75:

        score += 10

        reasons.append("Unusually long URL.")

    # -------------------------
    # Suspicious TLD
    # -------------------------

    tld = domain.split(".")[-1]

    if tld in SUSPICIOUS_TLDS:

        score += 20

        reasons.append("Suspicious top-level domain detected.")

    # -------------------------
    # '@'
    # -------------------------

    if "@" in url:

        score += 20

        reasons.append("Contains '@' symbol.")

    # -------------------------
    # Too many digits
    # -------------------------

    digits = sum(c.isdigit() for c in url)

    if digits >= 8:

        score += 10

        reasons.append("Contains many numeric characters.")

    # -------------------------
    # Final Score
    # -------------------------

    score = min(score, 100)

    if score <= 30:

        verdict = "Safe"

    elif score <= 60:

        verdict = "Suspicious"

    else:

        verdict = "Phishing"

    if not reasons:

        reasons.append("No obvious phishing indicators detected.")

    return verdict, score, reasons