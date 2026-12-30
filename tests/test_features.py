import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.feature_extractor import extract_features

url = "http://paypaI-login-verification.com/login"

features = extract_features(url)

for key, value in features.items():
    print(f"{key}: {value}")