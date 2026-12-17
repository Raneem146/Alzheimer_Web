
from flask import Flask, render_template, request, redirect, url_for
from predictor import predict_image
from PIL import Image
from io import BytesIO
import base64
from database import (
    init_db,
    save_analysis,
    get_all_analyses,
    get_analysis
)
from datetime import datetime, timedelta

import json
app = Flask(__name__)
init_db()
# Maximum upload size: 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.route("/")
def home():
    return render_template("index.html")



@app.route("/dashboard")
def dashboard():

    analyses = get_all_analyses()

    total = len(analyses)

    avg_confidence = round(
        sum(a["confidence"] for a in analyses) / total, 2
    ) if total else 0

    avg_time = round(
        sum(a["analysis_time"] for a in analyses) / total, 2
    ) if total else 0

    categories = [
        "Non Demented",
        "Very Mild Demented",
        "Mild Demented",
        "Moderate Demented"
    ]

    distribution = [
        sum(1 for a in analyses if a["prediction"] == category)
        for category in categories
    ]

    dates = [
        datetime.now().date() - timedelta(days=i)
        for i in range(6, -1, -1)
    ]

    activity_labels = [
        date.strftime("%d %b") for date in dates
    ]

    activity_counts = [
        sum(
            1 for a in analyses
            if a["created_at"][:10] == date.isoformat()
        )
        for date in dates
    ]

    return render_template(
        "dashboard.html",
        total=total,
        avg_confidence=avg_confidence,
        avg_time=avg_time,
        categories=categories,
        distribution=distribution,
        activity_labels=activity_labels,
        activity_counts=activity_counts
    )


@app.route("/analysis")
def analysis():
    return render_template("analysis.html")


@app.route("/history")
def history():

    analyses = get_all_analyses()

    total = len(analyses)

    latest = (
        analyses[0]["created_at"]
        if analyses else "—"
    )

    return render_template(
        "history.html",
        analyses=analyses,
        total=total,
        completed=total,
        latest=latest
    )

@app.route("/about-model")
def about_model():
    return render_template("about_model.html")


@app.route("/about-project")
def about_project():
    return render_template("about_project.html")


@app.route("/results")
def results():
    return redirect(url_for("analysis"))


@app.route("/predict", methods=["POST"])
def predict():

    file = request.files.get("file")

    if not file or not file.filename:
        return "Please upload an image.", 400

    image_bytes = file.read()

    try:
        with Image.open(BytesIO(image_bytes)) as img:

            image_format = img.format

            if image_format not in ["JPEG", "PNG"]:
                return "Unsupported image format.", 400

            img.verify()

    except Exception:
        return "Invalid image file.", 400

    try:

        result = predict_image(image_bytes)

        encoded_image = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        image_type = (
            "image/png"
            if image_format == "PNG"
            else "image/jpeg"
        )

        image_url = (
            f"data:{image_type};base64,{encoded_image}"
        )

        analysis_id = save_analysis(
            file.filename,
            image_url,
            result
        )

        return render_template(
            "results.html",
            result=result,
            image_url=image_url,
            filename=file.filename
        )


    except Exception:
        app.logger.exception("Prediction failed")
        return "An error occurred during analysis.", 500


@app.errorhandler(413)
def file_too_large(error):
    return "Image size must not exceed 10 MB.", 413

@app.route("/history/<int:analysis_id>")
def view_analysis(analysis_id):

    analysis = get_analysis(analysis_id)

    if analysis is None:
        return "Analysis not found", 404

    result = {
        "prediction": analysis["prediction"],
        "confidence": analysis["confidence"],
        "probabilities": json.loads(
            analysis["probabilities"]
        ),
        "analysis_time": analysis["analysis_time"]
    }

    return render_template(
        "results.html",
        result=result,
        image_url=analysis["image_url"],
        filename=analysis["filename"]
    )
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

