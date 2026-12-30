import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from utils.risk_calculator import calculate_risk

urls = [

    "https://google.com",

    "https://github.com",

    "https://amazon.in",

    "http://paypal-login-secure-update.xyz/login",

    "http://192.168.0.1/login",

    "https://bit.ly/3abcxyz",

    "https://secure-login-paypal-account-update.xyz"
]

for url in urls:

    verdict, score, reasons = calculate_risk(url)

    print("=" * 60)

    print(url)

    print("Verdict:", verdict)

    print("Risk:", score)

    print()

    for reason in reasons:

        print("-", reason)