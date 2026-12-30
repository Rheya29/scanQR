import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import joblib
import pandas as pd

from utils.feature_extractor import extract_features

model = joblib.load("model/phishing_model.pkl")

urls = [
    "https://google.com",
    "https://github.com",
    "https://amazon.in",
    "http://paypal-login-secure-update.xyz/login",
    "http://192.168.0.1/login",
    "https://bit.ly/3abcxyz"
]

for url in urls:

    features = pd.DataFrame([extract_features(url)])

    prediction = model.predict(features)[0]

    probability = model.predict_proba(features)[0]

    print("Classes:", model.classes_)

    print("=" * 50)
    print(url)
    print("Prediction:", prediction)
    print("Probability:", probability)