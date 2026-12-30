from flask import Flask, render_template, request, redirect, url_for, flash
import os

from werkzeug.utils import secure_filename

from utils.decoder import decode_qr
from utils.predictor import predict_url
from utils.risk_calculator import calculate_risk


app = Flask(__name__)

app.secret_key = "scansafe_secret_key"


# ============================================================
# Configuration
# ============================================================

UPLOAD_FOLDER = os.path.join("static", "uploads")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# Create uploads folder if it doesn't exist

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ============================================================
# Helper Function
# ============================================================

def allowed_file(filename):
    """
    Check if uploaded file has a valid image extension.
    """

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# ============================================================
# Home
# ============================================================

@app.route("/")
def home():

    return render_template("index.html")



# ============================================================
# QR Image Upload Scan
# ============================================================

@app.route("/scan", methods=["POST"])
def scan():

    # Check whether a file was submitted

    if "qr_image" not in request.files:

        flash("No file selected.")

        return redirect(url_for("home"))


    file = request.files["qr_image"]


    # Check whether a filename exists

    if file.filename == "":

        flash("Please choose a QR image.")

        return redirect(url_for("home"))


    # Check file type

    if file and allowed_file(file.filename):

        filename = secure_filename(file.filename)


        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )


        # Save uploaded image

        file.save(filepath)


        # ----------------------------------------------------
        # QR Decoding
        # ----------------------------------------------------

        decoded_url = decode_qr(filepath)


        if decoded_url is None:

            flash("No QR code detected in the uploaded image.")

            return redirect(url_for("home"))


        # ----------------------------------------------------
        # ML Prediction
        # ----------------------------------------------------

        ml_prediction, confidence = predict_url(decoded_url)


        # ----------------------------------------------------
        # Rule-Based Analysis
        # ----------------------------------------------------

        prediction, risk_score, reasons = calculate_risk(decoded_url)


        # ----------------------------------------------------
        # Result Page
        # ----------------------------------------------------

        return render_template(
            "result.html",
            image=filename,
            url=decoded_url,
            prediction=prediction,
            risk_score=risk_score,
            confidence=confidence,
            ml_prediction=ml_prediction,
            reasons=reasons
        )


    # Invalid file type

    flash("Only PNG, JPG and JPEG files are allowed.")

    return redirect(url_for("home"))


# ============================================================
# Webcam URL Analysis
# ============================================================

@app.route("/analyze-url", methods=["POST"])
def analyze_url():

    data = request.get_json()

    # Check whether URL was received
    if not data or "url" not in data:

        return {
            "success": False,
            "message": "No URL received."
        }, 400

    decoded_url = data["url"]

    # --------------------------------------------------------
    # ML Prediction
    # --------------------------------------------------------

    ml_prediction, confidence = predict_url(decoded_url)

    # --------------------------------------------------------
    # Rule-Based Analysis
    # --------------------------------------------------------

    prediction, risk_score, reasons = calculate_risk(decoded_url)

    # --------------------------------------------------------
    # Store Scan Results
    # --------------------------------------------------------

    app.config["LAST_SCAN"] = {

        "image": None,

        "url": decoded_url,

        "prediction": prediction,

        "risk_score": risk_score,

        "confidence": confidence,

        "ml_prediction": ml_prediction,

        "reasons": reasons
    }

    # Tell JavaScript where to go

    return {
        "success": True,
        "redirect": url_for("webcam_result")
    }


    # --------------------------------------------------------
    # Store Scan Results
    # --------------------------------------------------------

    app.config["LAST_SCAN"] = {

        "image": filename,

        "url": decoded_url,

        "prediction": prediction,

        "risk_score": risk_score,

        "confidence": confidence,

        "ml_prediction": ml_prediction,

        "reasons": reasons
    }


    # Tell JavaScript where to go

    return {
        "success": True,
        "redirect": url_for("webcam_result")
    }


# ============================================================
# Webcam Result Page
# ============================================================

@app.route("/webcam-result")
def webcam_result():

    scan = app.config.get("LAST_SCAN")


    # If there is no scan available

    if not scan:

        return redirect(url_for("home"))


    return render_template(
        "result.html",

        image=scan.get("image"),

        url=scan["url"],

        prediction=scan["prediction"],

        risk_score=scan["risk_score"],

        confidence=scan["confidence"],

        ml_prediction=scan["ml_prediction"],

        reasons=scan["reasons"]
    )


# ============================================================
# Run Application
# ============================================================

if __name__ == "__main__":

    app.run(debug=True)