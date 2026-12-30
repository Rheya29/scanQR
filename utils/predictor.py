import joblib
import pandas as pd

from utils.feature_extractor import extract_features

# Load model once
model = joblib.load("model/phishing_model.pkl")


def predict_url(url):
    """
    Returns the ML prediction and confidence.
    """

    features = extract_features(url)

    X = pd.DataFrame([features])

    if hasattr(model, "feature_names_in_"):
        X = X[list(model.feature_names_in_)]

    prediction = model.predict(X)[0]

    probabilities = model.predict_proba(X)[0]

    confidence = round(max(probabilities) * 100)

    # Dataset labels:
    # 0 = Phishing
    # 1 = Legitimate

    if prediction == 1:
        prediction = "Safe"
    else:
        prediction = "Phishing"

    return prediction, confidence
