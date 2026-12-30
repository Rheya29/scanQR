import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.predictor import analyze_url

urls = [

    "https://google.com",

    "https://github.com",

    "http://paypal-login-secure-update.xyz/login",

    "http://192.168.0.1/login",

    "https://bit.ly/3abcxyz",

    "https://amazon.in"

]

for url in urls:

    result = analyze_url(url)

    print("=" * 60)

    print("URL:", url)

    print("Prediction:", result["prediction"])

    print("Risk:", result["risk_score"])

    print("Confidence:", result["confidence"])

    print("Reasons:")

    for reason in result["reasons"]:

        print("-", reason)

    print()