from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, SoilReading
import math

app = Flask(__name__)

# -------------------------
# DATABASE CONFIG
# -------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# -------------------------
# SFI CALCULATION
# -------------------------
def calculate_sfi(N, P, K, ph, moisture):
    Nn = min(N / 280, 1)
    Pn = min(P / 25, 1)
    Kn = min(K / 200, 1)
    pHn = max(0, 1 - abs(ph - 6.5) / 3.5)
    Mn = min(moisture / 30, 1)

    sfi = (
        0.30 * Nn +
        0.20 * Pn +
        0.20 * Kn +
        0.15 * pHn +
        0.15 * Mn
    )

    return round(max(min(sfi, 1), 0), 3)


def fertility_verdict(sfi):
    if sfi < 0.40:
        return "Infertile"
    elif sfi < 0.55:
        return "Poor Fertility"
    elif sfi < 0.70:
        return "Average Fertility"
    elif sfi < 0.85:
        return "Good Fertility"
    else:
        return "Very Fertile"


# -------------------------
# OFFLINE AQI ESTIMATION
# -------------------------
def estimate_aqi(lat, lon):
    if lat >= 26 and lon <= 88:
        return 180, "Unhealthy"
    if lat >= 22 and lon > 88:
        return 150, "Unhealthy"
    if lon <= 74:
        return 110, "Moderate"
    if lat < 20:
        return 80, "Moderate"
    return 60, "Satisfactory"


# -------------------------
# HOME → MANUAL FORM
# -------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        lat = request.form.get("latitude")
        lon = request.form.get("longitude")

        if not lat or not lon:
            return "Location not available. Please allow GPS.", 400

        name = request.form.get("name")

        N = float(request.form["nitrogen"])
        P = float(request.form["phosphorus"])
        K = float(request.form["potassium"])
        ph = float(request.form["ph"])
        moisture = float(request.form["moisture"])

        sfi = calculate_sfi(N, P, K, ph, moisture)
        verdict = fertility_verdict(sfi)

        reading = SoilReading(
            name=name,
            nitrogen=N,
            phosphorus=P,
            potassium=K,
            ph=ph,
            moisture=moisture,
            sfi=sfi,
            verdict=verdict,
            latitude=float(lat),
            longitude=float(lon)
        )

        db.session.add(reading)
        db.session.commit()

        return redirect(url_for("heatmap"))

    return render_template("index.html")


# -------------------------
# CONNECT DEVICE PAGE
# -------------------------
@app.route("/connect")
def connect():
    return render_template("connect.html")


# -------------------------
# DEVICE SUBMISSION (HARDCODED SENSOR DATA)
# -------------------------
@app.route("/device_submit", methods=["POST"])
def device_submit():
    data = request.json

    name = data.get("name")
    lat = data.get("latitude")
    lon = data.get("longitude")

    if not name or not lat or not lon:
        return jsonify({"error": "Invalid device data"}), 400

    # 🔒 HARD-CODED DEVICE VALUES (SIMULATED SENSOR)
    N = 180
    P = 35
    K = 160
    ph = 6.8
    moisture = 28

    sfi = calculate_sfi(N, P, K, ph, moisture)
    verdict = fertility_verdict(sfi)

    reading = SoilReading(
        name=name,
        nitrogen=N,
        phosphorus=P,
        potassium=K,
        ph=ph,
        moisture=moisture,
        sfi=sfi,
        verdict=verdict,
        latitude=float(lat),
        longitude=float(lon)
    )

    db.session.add(reading)
    db.session.commit()

    return jsonify({"success": True})


# -------------------------
# MAP DATA API
# ALWAYS RETURNS LATEST ENTRY
# -------------------------
@app.route("/nearest_sfi")
def nearest_sfi():
    latest = SoilReading.query.order_by(
        SoilReading.created_at.desc()
    ).first()

    if not latest:
        return jsonify({"error": "No soil data available"})

    aqi, category = estimate_aqi(latest.latitude, latest.longitude)

    return jsonify({
        "name": latest.name,
        "sfi": latest.sfi,
        "verdict": latest.verdict,
        "aqi": aqi,
        "aqi_category": category,
        "latitude": latest.latitude,
        "longitude": latest.longitude
    })


# -------------------------
# HEATMAP PAGE
# -------------------------
@app.route("/heatmap")
def heatmap():
    return render_template("heatmap.html")


# -------------------------
# SUGGESTIONS DASHBOARD
# -------------------------
@app.route("/suggestions")
def suggestions():
    return render_template("suggestions.html")


# -------------------------
# VIEW DATABASE RECORDS
# -------------------------
@app.route("/records")
def records():
    records = SoilReading.query.order_by(
        SoilReading.created_at.desc()
    ).all()

    return render_template("records.html", records=records)


# -------------------------
# RUN SERVER
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
