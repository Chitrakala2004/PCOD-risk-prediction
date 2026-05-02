from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
import sqlite3
import pickle
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle 
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from io import BytesIO
import os


app = Flask(__name__)
app.secret_key = "pcod_secret_key"

DB_NAME = "pcod.db"

# ---------------- DB CONNECTION ----------------
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- HOME ----------------
@app.route("/")
def index():
    return render_template("index.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"status": "error", "msg": "No JSON received"}), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not password:
        return jsonify({"status": "error", "msg": "Missing fields"}), 400

    hashed_password = generate_password_hash(password)

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, hashed_password)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"status": "error", "msg": "User exists"})
    finally:
        conn.close()

    return jsonify({"status": "success"})


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"status": "error"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"status": "error"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user["password"], password):
        session["user"] = username
        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "error"}), 401


# ---------------- PROTECTED HOME ----------------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/")
    return render_template("home.html")

# ---------------- ABOUT US ----------------
@app.route("/about")
def about():
    if "user" not in session:
        return redirect("/")
    return render_template("about.html")


# ---------------- PREDICTION PAGE ----------------
@app.route("/prediction")
def prediction():
    if "user" not in session:
        return redirect("/")
    return render_template("prediction.html")


# ---------------- PREDICT API ----------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        # -------- INPUTS --------
        age = float(data["age"])
        height_cm = float(data["height"])
        weight = float(data["weight"])
        cycle = int(data["cycle"])
        cycle_length = int(data["cycle_length"])
        weight_gain = int(data["weight_gain"])
        hair_growth = int(data["hair_growth"])
        skin_darkening = int(data["skin_darkening"])
        hair_loss = int(data["hair_loss"])
        pimples = int(data["pimples"])
        fast_food = int(data["fast_food"])
        exercise = int(data["exercise"])

        # -------- BMI --------
        height_m = height_cm / 100
        bmi = round(weight / (height_m ** 2), 2)

        # -------- LOAD MODEL --------
        with open("pcod_model.pkl", "rb") as f:
            loaded_obj = pickle.load(f)

        # -------- HANDLE PIPELINE / TUPLE --------
        if isinstance(loaded_obj, tuple):
            model, scaler = loaded_obj
            features = [[
                age, height_cm, weight, bmi,
                cycle, cycle_length, weight_gain,
                hair_growth, skin_darkening, hair_loss,
                pimples, fast_food, exercise
            ]]
            features = scaler.transform(features)
            prob = model.predict_proba(features)[0][1]
        else:
            model = loaded_obj
            features = [[
                age, height_cm, weight, bmi,
                cycle, cycle_length, weight_gain,
                hair_growth, skin_darkening, hair_loss,
                pimples, fast_food, exercise
            ]]
            prob = model.predict_proba(features)[0][1]

        risk_percent = round(prob * 100, 2)

        # -------- MEDICAL RULE BOOST --------
        # Removed manual inflation of risk percent to rely solely on RandomForest accuracy.
        risk_percent = min(round(risk_percent, 2), 99)


        # -------- RISK LEVEL --------
        if risk_percent < 30:
            level = "Low"
        elif risk_percent < 60:
            level = "Medium"
        else:
            level = "High"

        # after risk_percent & level calculation

        # -------- RISK EXPLANATION --------
        reasons = []

        if cycle == 1:
            reasons.append("irregular menstrual cycles")
        if cycle_length > 35:
            reasons.append("a prolonged cycle length")
        if bmi >= 25:
            reasons.append("a higher than optimal BMI")
        if weight_gain == 1:
            reasons.append("recent weight gain")
        if hair_growth == 1:
            reasons.append("excess body hair growth")
        if pimples == 1:
            reasons.append("frequent acne")
        if fast_food == 1:
            reasons.append("high fast food consumption")
        if exercise == 0:
            reasons.append("a lack of regular exercise")

        if not reasons:
            explanation = "Your health profile looks great. We did not detect any major indicators of PCOD."
        else:
            factors = ", ".join(reasons[:-1]) + (" and " if len(reasons) > 1 else "") + reasons[-1] if len(reasons) > 1 else reasons[0]
            if level == "Low":
                explanation = f"You have very mild risk factors, such as {factors}. Maintaining a balanced lifestyle can keep these symptoms in check."
            elif level == "Medium":
                explanation = f"Your health details indicate a moderate potential for PCOD, primarily due to factors like {factors}. Consider adjusting your diet and routine, or speaking with a professional if symptoms continue."
            else:
                explanation = f"Our model detected a significant probability of PCOD. A combination of {factors} strongly contributes to this risk level. We recommend consulting a healthcare provider for an accurate medical diagnosis."

        # -------- DYNAMIC CARE PLAN --------
        plan_points = []
        if bmi >= 25:
            plan_points.append("Weight Management: Aim for a caloric deficit and 150+ minutes of cardio weekly to reduce BMI.")
        if fast_food == 1:
            plan_points.append("Dietary Adjustment: Cut down on processed foods and sugars which spike insulin levels.")
        if exercise == 0:
            plan_points.append("Exercise Routine: Begin with 20 minutes of daily brisk walking or yoga.")
        if cycle == 1 or cycle_length > 35:
            plan_points.append("Menstrual Health: Consult a gynecologist to regulate cycles. Consider Myo-inositol supplements upon medical advice.")
        if hair_growth == 1 or pimples == 1:
            plan_points.append("Hormonal Balance: Spearmint tea and anti-inflammatory foods can help manage acne and excess hair growth.")
        
        if not plan_points:
            plan_points.append("Maintain your current healthy lifestyle with a balanced diet and regular exercise.")
            
        care_plan_str = " | ".join(plan_points)

        # -------- SAVE TO DB --------
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO prediction_history
            (username, age, height, weight, bmi, risk_percent, risk_level, date, care_plan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
            session["user"],
            age,
            height_cm,
            weight,
            bmi,
            risk_percent,
            level,
            datetime.now().strftime("%d-%m-%Y"),
            care_plan_str
        ))

        conn.commit()
        conn.close()


        return jsonify({
            "bmi": bmi,
            "risk_percent": risk_percent,
            "risk_level": level,
            "explanation" : explanation
        })
    
            

    except Exception as e:
        print("PREDICTION ERROR:", e)
        return jsonify({"error": "Prediction failed"}), 500

@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, age, height, weight, bmi, risk_percent, risk_level, date
    FROM prediction_history
    WHERE id IN (
        SELECT MAX(id)
        FROM prediction_history
        WHERE username = ?
        GROUP BY date
    )
    ORDER BY id DESC
    """, (session["user"],))

    records = cursor.fetchall()
    conn.close()

    return render_template("history.html", records=records)

@app.route("/download/<int:pid>")
def download(pid):
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT username, age, height, weight, bmi,
           risk_percent, risk_level, date, care_plan
    FROM prediction_history
    WHERE id = ? AND username = ?
    """, (pid, session["user"]))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return "Report not found", 404

    buffer = BytesIO()
    
    # Custom Margins
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=40, leftMargin=40,
        topMargin=50, bottomMargin=50
    )

    styles = getSampleStyleSheet()
    
    # Professional Styling Configuration
    title_style = styles["Title"]
    title_style.textColor = colors.HexColor("#e91e63")
    title_style.fontSize = 18
    title_style.spaceAfter = 18

    header_style = styles["Heading2"]
    header_style.textColor = colors.HexColor("#333333")
    header_style.spaceBefore = 15
    header_style.spaceAfter = 10

    normal_style = styles["Normal"]
    normal_style.fontSize = 11
    normal_style.leading = 14

    elements = []

    # -------- REPORT HEADER --------
    elements.append(Paragraph("<b>WomenCare Assessment System</b>", title_style))
    elements.append(Paragraph("<font size=11 color='#777777'>Confidential PCOD Risk Assessment Report</font>", styles["Title"]))
    elements.append(Spacer(1, 20))

    # -------- PATIENT INFO TABLE --------
    user_info_data = [
        ["Patient Name:", row['username'], "Date of Report:", row['date']],
        ["Age:", str(row['age']), "Evaluation:", "Automated Screening"]
    ]
    
    info_table = Table(user_info_data, colWidths=[90, 160, 100, 150])
    info_table.setStyle(TableStyle([
        ("FONT", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONT", (2, 0), (2, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#333333")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 15))

    # -------- VITAL STATS TABLE --------
    elements.append(Paragraph("1. Health Indicators", header_style))
    
    table_data = [
        ["Parameter", "Recorded Value"],
        ["Height (cm)", str(row["height"])],
        ["Weight (kg)", str(row["weight"])],
        ["Body Mass Index (BMI)", str(row["bmi"])],
    ]

    stats_table = Table(table_data, colWidths=[250, 250])
    stats_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e91e63")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ("FONT", (0, 1), (-1, -1), "Helvetica"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fcfcfc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 15))

    # -------- PREDICTIVE ANALYSIS --------
    elements.append(Paragraph("2. Risk Assessment", header_style))

    risk_color = colors.HexColor("#4CAF50") # Low - Green
    if row["risk_level"] == "Medium":
        risk_color = colors.HexColor("#FF9800") # Medium - Orange
    elif row["risk_level"] == "High":
        risk_color = colors.HexColor("#F44336") # High - Red

    risk_data = [
        ["Risk Percentage Profile:", f"{row['risk_percent']} %"],
        ["Risk Significance:", row["risk_level"]]
    ]
    
    risk_table = Table(risk_data, colWidths=[250, 250])
    risk_table.setStyle(TableStyle([
        ("FONT", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONT", (1, 0), (1, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (1, 1), (1, 1), risk_color), 
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(risk_table)
    elements.append(Spacer(1, 10))
    
    if row["risk_level"] == "Low":
        explanation = "A low predictive risk suggests your lifestyle is supporting hormonal balance."
    elif row["risk_level"] == "Medium":
        explanation = "You have a moderate risk level. Dietary changes and an active lifestyle can help restore balance."
    else:
        explanation = "High risk detected. It is highly recommended that you consult a Gynecologist for clinical diagnosis."

    elements.append(Paragraph(f"<b>Observation Note:</b> {explanation}", normal_style))
    elements.append(Spacer(1, 15))

    # -------- CARE PLAN SUMMARY --------
    elements.append(Paragraph("3. Recommended Care Plan Actions", header_style))
    
    if row["care_plan"]:
        care_points = row["care_plan"].split(" | ")
        for point in care_points:
            elements.append(Paragraph(f"• {point}", normal_style))
            elements.append(Spacer(1, 6))
    else:
        elements.append(Paragraph("• Adjust diet and exercise. Monitor symptoms.", normal_style))
         
    elements.append(Spacer(1, 40))

    # -------- DISCLAIMER LINE --------
    elements.append(Paragraph(
        "<font size=9 color='grey'><b>⚠ DISCLAIMER:</b> This report uses a machine learning algorithm based on the provided parameters. "
        "It is strictly for informational and early-screening purposes and does NOT replace a professional medical diagnosis or lab test.</font>",
        styles["Normal"]
    ))

    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="WomenCare_PCOD_Report.pdf",
        mimetype="application/pdf"
    )

@app.route("/care")
def care():
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT risk_percent, risk_level, care_plan
        FROM prediction_history
        WHERE username = ?
        ORDER BY id DESC
        LIMIT 1
    """, (session["user"],))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return render_template("care.html", risk=None)

    care_list = []
    if row["care_plan"]:
        care_list = row["care_plan"].split(" | ")

    return render_template(
        "care.html",
        risk=row["risk_level"],
        percent=round(row["risk_percent"], 2),
        care_list=care_list
    )

# ---------------- FEEDBACK ----------------
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if "user" not in session:
        return redirect("/")
        
    if request.method == "POST":
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"status": "error", "msg": "No JSON received"}), 400
            
        rating = data.get("rating")
        comments = data.get("comments")
        
        if not rating or not comments:
            return jsonify({"status": "error", "msg": "Missing rating or comments"}), 400
            
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO feedback (username, rating, comments, date)
            VALUES (?, ?, ?, ?)
        """, (session["user"], rating, comments, datetime.now().strftime("%d-%m-%Y %H:%M:%S")))
        conn.commit()
        conn.close()
        
        return jsonify({"status": "success", "msg": "Feedback submitted successfully"})
        
    return render_template("feedback.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
