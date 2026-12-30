import math
import re
from collections import Counter
from urllib.parse import urlparse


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
    "otp"
]

URL_SHORTENERS = [
    "bit.ly",
    "tinyurl.com",
    "goo.gl",
    "t.co",
    "is.gd",
    "ow.ly",
    "buff.ly",
    "rebrand.ly",
    "cutt.ly"
]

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
    "work",
    "zip",
    "mov",
    "support",
    "info",
}


def is_ip_address(domain):
    """
    Returns True if the domain (without port) is an IPv4 address.
    """

    host = domain.split(":")[0]
    pattern = r"^\d{1,3}(\.\d{1,3}){3}$"

    return re.match(pattern, host) is not None


def _shannon_entropy(text):
    """
    Compute Shannon entropy of a string.
    """

    if not text:
        return 0.0

    counts = Counter(text)
    length = len(text)
    return round(
        -sum((c / length) * math.log2(c / length) for c in counts.values()),
        4,
    )


def _normalize_host(netloc):
    """
    Extract lowercase hostname without port or leading 'www.' prefix
    so bare domains and www-prefixed domains are treated uniformly.
    """

    host = netloc.lower().split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    return host


def extract_features(url):
    """
    Extract cybersecurity-related features from a URL.
    Returns a dictionary with consistent feature names and order.
    """

    parsed = urlparse(url)

    raw_netloc = parsed.netloc.lower()
    domain = _normalize_host(raw_netloc)
    path = parsed.path.lower()
    full_url = url.lower()

    # Strip leading 'www.' from URL for structural counts to avoid www. bias
    normalized_url = re.sub(r"^(https?://)www\.", r"\1", full_url)

    try:
        port = parsed.port
    except ValueError:
        port = None

    tld = domain.rsplit(".", 1)[-1] if "." in domain else ""

    features = {
        "url_length": len(normalized_url),
        "https": 1 if parsed.scheme.lower() == "https" else 0,
        "dot_count": normalized_url.count("."),
        "digit_count": sum(c.isdigit() for c in normalized_url),
        "special_char_count": len(re.findall(r"[@_\-\?\=\&\%\#]", normalized_url)),
        "contains_ip": 1 if is_ip_address(domain) else 0,
        "contains_at": 1 if "@" in url else 0,
        "contains_hyphen": 1 if "-" in domain else 0,
        "subdomain_count": max(domain.count(".") - 1, 0),
        "uses_shortener": 1 if any(short in domain for short in URL_SHORTENERS) else 0,
        "slash_count": normalized_url.count("/"),
        "question_count": normalized_url.count("?"),
        "equal_count": normalized_url.count("="),
        "ampersand_count": normalized_url.count("&"),
        "underscore_count": normalized_url.count("_"),
        "percent_count": normalized_url.count("%"),
        "domain_length": len(domain),
        "path_length": len(path),
        "keyword_count": sum(
            keyword in full_url
            for keyword in SUSPICIOUS_KEYWORDS
        ),
        "suspicious_tld": 1 if tld in SUSPICIOUS_TLDS else 0,
        "url_entropy": _shannon_entropy(normalized_url),
        "domain_entropy": _shannon_entropy(domain),
        "is_punycode": 1 if "xn--" in raw_netloc else 0,
        "has_nonstandard_port": 1 if port not in (None, 80, 443) else 0,
    }

    return features
