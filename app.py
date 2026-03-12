from flask import Flask, jsonify, render_template, request, redirect, session
import sqlite3
import re
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DB CONNECTION ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- NLP ----------------
def detect_intent(msg):
    msg = msg.lower()
    if re.search(r"attendance|percent|classes", msg):
        return "attendance"
    if re.search(r"eligible|eligibility|exam", msg):
        return "eligibility"
    if re.search(r"event|fest", msg):
        return "events"
    if re.search(r"timetable|schedule", msg):
        return "timetable"
    return "unknown"

# ---------------- LOG QUERY ----------------
def log_query(user_id, text):
    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO logs (user_id, query, time) VALUES (?, ?, ?)",
            (user_id, text, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
    except:
        pass  # logging failure should not break app

# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")

# ---------------- LOGIN PAGE ----------------
@app.route("/login")
def login_page():
    return render_template("login.html")

# ---------------- LOGIN ACTION ----------------
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    ).fetchone()
    conn.close()

    if user:
        session["user_id"] = user["user_id"]
        session["name"] = user["name"]
        session["role"] = user["role"]
        return redirect("/ui")
    return "Invalid Login"

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- UI ----------------
@app.route("/ui")
def ui():
    if "user_id" not in session:
        return redirect("/login")
    return render_template(
        "index.html",
        name=session["name"],
        role=session["role"]
    )

# ---------------- SUBJECT LIST ----------------
@app.route("/subjects")
def subjects():
    if "user_id" not in session:
        return redirect("/login")

    student_id = session["user_id"]
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT subject FROM attendance WHERE student_id=?",
        (student_id,)
    ).fetchall()
    conn.close()

    return jsonify([r["subject"] for r in rows])

# ---------------- SUBJECT ATTENDANCE ----------------
@app.route("/attendance/<subject>")
def attendance(subject):
    if "user_id" not in session:
        return redirect("/login")

    student_id = session["user_id"]
    subject_lower = subject.lower()

    conn = get_db()
    row = conn.execute(
        "SELECT * FROM attendance WHERE student_id=? AND lower(subject)=?",
        (student_id, subject_lower)
    ).fetchone()
    conn.close()

    log_query(student_id, f"attendance {subject}")

    if not row:
        return jsonify({"error": "No data found"})

    percent = (row["attended_classes"] / row["total_classes"]) * 100

    return jsonify({
        "subject": row["subject"],
        "attendance": round(percent, 2)
    })

# ---------------- SUBJECT ELIGIBILITY ----------------
@app.route("/eligibility/<subject>")
def eligibility(subject):
    if "user_id" not in session:
        return redirect("/login")

    student_id = session["user_id"]
    subject_lower = subject.lower()

    conn = get_db()
    row = conn.execute(
        "SELECT * FROM attendance WHERE student_id=? AND lower(subject)=?",
        (student_id, subject_lower)
    ).fetchone()
    conn.close()

    log_query(student_id, f"eligibility {subject}")

    if not row:
        return jsonify({"error": "No data found"})

    A = row["attended_classes"]
    T = row["total_classes"]
    R = row["remaining_classes"]

    needed = 0.75 * (T + R) - A

    if needed <= 0:
        msg = "You are already eligible for the exam."
    elif needed > R:
        msg = "It is not possible to reach 75% with remaining classes."
    else:
        msg = f"You need to attend at least {int(needed) + 1} more classes."

    return jsonify({
        "subject": row["subject"],
        "result": msg
    })

# ---------------- EVENTS ----------------
@app.route("/events")
def events():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM events ORDER BY date LIMIT 10"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

# ---------------- TIMETABLE ----------------
@app.route("/timetable")
def timetable():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()
    rows = conn.execute("SELECT * FROM timetable").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True, port=8000)
