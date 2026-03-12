from flask import Flask, jsonify, render_template, request, redirect, session
import sqlite3
import re
from datetime import datetime
import random

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DB CONNECTION ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- ENHANCED NLP ----------------
class EnhancedNLP:
    def __init__(self):
        self.conversation_state = {}

        self.responses = {
            'greeting': [
                "Hi! I'm your ERP assistant. How can I help you today?",
                "Hello! What would you like to know?",
                "Hey there! Ask me about attendance, marks, events, or your schedule."
            ],
            'thanks': [
                "You're welcome! Anything else I can help with?",
                "Happy to help! Let me know if you need anything else.",
                "Glad I could assist! 😊"
            ],
            'help': [
                "I can help you with:\n• Check attendance for any subject\n• View exam eligibility\n• Show internal marks\n• View notifications\n• Show upcoming events\n• Display your timetable\n• Check faculty availability\n\nJust ask or use the Quick Actions!",
            ],
            'not_understood': [
                "I'm not sure I understood that. Could you rephrase? I can help with attendance, marks, notifications, events, timetable, eligibility, or faculty availability.",
                "I didn't catch that. Try asking about your marks, notifications, attendance, or class schedule.",
            ]
        }

    def detect_intent(self, msg, user_id):
        msg_lower = msg.lower().strip()

        # Check conversation state
        if user_id in self.conversation_state:
            state = self.conversation_state[user_id]
            if state.get('waiting_for_subject'):
                action_type = state.get('action_type')
                del self.conversation_state[user_id]
                if action_type == 'attendance':
                    return 'attendance', {'subject': msg_lower}
                elif action_type == 'eligibility':
                    return 'eligibility', {'subject': msg_lower}
                elif action_type == 'marks':
                    return 'marks', {'subject': msg_lower}
            if state.get('waiting_for_faculty'):
                del self.conversation_state[user_id]
                return 'faculty_availability', {'faculty_name': msg}

        # Greeting
        if re.search(r'^(hi|hello|hey|good morning|good afternoon|good evening)[\s!.?]*$', msg_lower):
            return 'greeting', {}

        # Thanks
        if re.search(r'^(thanks|thank you|thx)[\s!.?]*$', msg_lower):
            return 'thanks', {}

        # Help
        if re.search(r'(help|what can you do|features|commands)', msg_lower):
            return 'help', {}

        # Notifications
        if re.search(r'(notification|notice|announcement|alert|news|update)', msg_lower):
            return 'notifications', {}

        # Internal Marks
        if re.search(r'^(marks|grades|score|result)[\s!.?]*$', msg_lower) or msg_lower in ['marks', 'grades', 'result', 'results']:
            return 'ask_subject', {'action_type': 'marks'}
        if re.search(r'(marks|grades|score|result|ia1|ia2|internal|assignment|quiz)', msg_lower):
            subject = self.extract_subject(msg_lower)
            if subject:
                return 'marks', {'subject': subject}
            return 'ask_subject', {'action_type': 'marks'}

        # Faculty availability
        if re.search(r'(faculty|professor|prof|teacher|available|availability)', msg_lower):
            faculty_name = self.extract_faculty(msg_lower)
            if faculty_name:
                return 'faculty_availability', {'faculty_name': faculty_name}
            return 'ask_faculty', {}

        # Attendance
        if re.search(r'^attendance[\s!.?]*$', msg_lower) or msg_lower == 'attendance':
            return 'ask_subject', {'action_type': 'attendance'}
        if re.search(r'attendance', msg_lower):
            subject = self.extract_subject(msg_lower)
            if subject:
                return 'attendance', {'subject': subject}
            return 'ask_subject', {'action_type': 'attendance'}

        # Eligibility
        if re.search(r'^(eligible|eligibility)[\s!.?]*$', msg_lower) or msg_lower in ['eligibility', 'eligible']:
            return 'ask_subject', {'action_type': 'eligibility'}
        if re.search(r'(eligible|eligibility|exam)', msg_lower):
            subject = self.extract_subject(msg_lower)
            if subject:
                return 'eligibility', {'subject': subject}
            return 'ask_subject', {'action_type': 'eligibility'}

        # Events
        if re.search(r'(event|fest|program|activity)', msg_lower):
            return 'events', {}

        # Timetable
        if re.search(r'(timetable|schedule|class)', msg_lower):
            return 'timetable', {}

        return 'not_understood', {}

    def extract_subject(self, msg):
        msg = re.sub(r'\b(in|for|of|about|the|my|a|an|what|show|tell|is|am|i)\b', '', msg, flags=re.IGNORECASE).strip()
        msg = re.sub(r'\b(attendance|eligibility|eligible|exam|subject|marks|grades|score|result|internal)\b', '', msg, flags=re.IGNORECASE).strip()
        subjects = ['dbms', 'physics', 'maths', 'chemistry', 'biology', 'english', 'os', 'data structures', 'networks', 'electronics', 'web']
        for subject in subjects:
            if subject in msg.lower():
                return subject
        if msg and len(msg) > 2:
            return msg
        return None

    def extract_faculty(self, msg):
        msg = re.sub(r'\b(faculty|professor|prof|teacher|is|available|availability|check|show|tell|me|about|the)\b', '', msg, flags=re.IGNORECASE).strip()
        if msg and len(msg) > 2:
            return msg.strip()
        return None

    def set_waiting_for_subject(self, user_id, action_type):
        self.conversation_state[user_id] = {'waiting_for_subject': True, 'action_type': action_type}

    def set_waiting_for_faculty(self, user_id):
        self.conversation_state[user_id] = {'waiting_for_faculty': True}

    def get_response(self, intent):
        if intent in self.responses:
            return random.choice(self.responses[intent])
        return random.choice(self.responses['not_understood'])

nlp = EnhancedNLP()

# ---------------- LOG QUERY ----------------
def log_query(user_id, text):
    try:
        conn = get_db()
        conn.execute("INSERT INTO logs (user_id, query, time) VALUES (?, ?, ?)",
                     (user_id, text, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except:
        pass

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
    user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password)).fetchone()
    conn.close()
    if user:
        session["user_id"] = user["user_id"]
        session["name"] = user["name"]
        session["role"] = user["role"]
        session["department"] = user["department"]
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
    return render_template("index.html", name=session["name"], role=session["role"])

# ---------------- API: GET SUBJECTS ----------------
@app.route("/api/subjects")
def api_subjects():
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    student_id = session["user_id"]
    conn = get_db()
    rows = conn.execute("SELECT DISTINCT subject FROM attendance WHERE student_id=?", (student_id,)).fetchall()
    conn.close()
    return jsonify([r["subject"] for r in rows])

# ---------------- API: GET FACULTIES ----------------
@app.route("/api/faculties")
def api_faculties():
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    conn = get_db()
    rows = conn.execute("SELECT DISTINCT name FROM users WHERE role='faculty'").fetchall()
    conn.close()
    return jsonify([r["name"] for r in rows])

# ---------------- API: NOTIFICATIONS ----------------
@app.route("/api/notifications")
def api_notifications():
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    dept = session.get("department", "All")
    try:
        conn = get_db()
        rows = conn.execute(
            "SELECT * FROM notifications WHERE department='All' OR department=? ORDER BY created_at DESC",
            (dept,)
        ).fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows])
    except Exception as e:
        return jsonify({"error": f"Database error: {str(e)}. Please run create_db.py to rebuild the database."}), 500

# ---------------- CHAT API ----------------
@app.route("/api/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401

    data = request.get_json()
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Empty message"}), 400

    student_id = session["user_id"]
    dept = session.get("department", "All")
    intent, extra_info = nlp.detect_intent(message, student_id)
    log_query(student_id, message)

    response = ""
    response_type = "text"
    options = []

    # ── greeting / thanks / help ──────────────────────────────────────
    if intent == 'greeting':
        response = nlp.get_response('greeting')

    elif intent == 'thanks':
        response = nlp.get_response('thanks')

    elif intent == 'help':
        response = nlp.get_response('help')

    # ── notifications ─────────────────────────────────────────────────
    elif intent == 'notifications':
        try:
            conn = get_db()
            rows = conn.execute(
                "SELECT * FROM notifications WHERE department='All' OR department=? ORDER BY created_at DESC LIMIT 10",
                (dept,)
            ).fetchall()
            conn.close()

            if rows:
                type_icons = {'exam': '📝', 'urgent': '🚨', 'event': '📅', 'general': '📢'}
                response = f"🔔 Notifications ({len(rows)}):\n\n"
                for n in rows:
                    icon = type_icons.get(n['type'], '📢')
                    date_str = n['created_at'][:10]
                    response += f"{icon} {n['title']}\n"
                    response += f"   {n['message']}\n"
                    response += f"   🗓 {date_str}\n\n"
            else:
                response = "No notifications at the moment."
        except Exception as e:
            response = "⚠️ Notifications unavailable. Please run create_db.py to set up the latest database."

    # ── ask for subject ───────────────────────────────────────────────
    elif intent == 'ask_subject':
        action_type = extra_info.get('action_type')
        nlp.set_waiting_for_subject(student_id, action_type)

        conn = get_db()
        rows = conn.execute(
            "SELECT DISTINCT subject FROM attendance WHERE student_id=?", (student_id,)
        ).fetchall()
        conn.close()

        subjects = [r["subject"] for r in rows]
        if subjects:
            response_type = "subject_buttons"
            options = subjects
            if action_type == 'attendance':
                response = "📊 Which subject's attendance would you like to check?"
            elif action_type == 'eligibility':
                response = "✓ For which subject do you want to check eligibility?"
            else:
                response = "📝 Which subject's marks would you like to view?"
        else:
            response = "No records found in the system."

    # ── internal marks ────────────────────────────────────────────────
    elif intent == 'marks':
        subject = extra_info.get('subject', '')
        try:
            if subject:
                conn = get_db()
                rows = conn.execute(
                    "SELECT * FROM internal_marks WHERE student_id=? AND lower(subject) LIKE ? ORDER BY test_name",
                    (student_id, f'%{subject.lower()}%')
                ).fetchall()
                conn.close()

                if rows:
                    subj_name = rows[0]['subject']
                    total_obtained = sum(r['obtained'] for r in rows)
                    total_max = sum(r['max_marks'] for r in rows)
                    overall_pct = round((total_obtained / total_max) * 100, 1)

                    if overall_pct >= 80:
                        grade_icon = "🏆 Excellent"
                    elif overall_pct >= 60:
                        grade_icon = "✅ Good"
                    elif overall_pct >= 40:
                        grade_icon = "⚠️ Average"
                    else:
                        grade_icon = "❌ Needs Improvement"

                    response = f"📝 Internal Marks — {subj_name}\n\n"
                    for r in rows:
                        pct = round((r['obtained'] / r['max_marks']) * 100, 1)
                        bar = "█" * int(pct / 10) + "░" * (10 - int(pct / 10))
                        response += f"• {r['test_name']:<12} {r['obtained']:>2}/{r['max_marks']}  [{bar}] {pct}%\n"
                    response += f"\n──────────────────────────\n"
                    response += f"Total: {total_obtained}/{total_max} ({overall_pct}%)\n"
                    response += f"Grade: {grade_icon}"
                else:
                    response = f"No marks found for '{subject}'. Please check the subject name."
            else:
                conn = get_db()
                rows = conn.execute(
                    "SELECT DISTINCT subject FROM attendance WHERE student_id=?", (student_id,)
                ).fetchall()
                conn.close()
                subjects = [r["subject"] for r in rows]
                if subjects:
                    nlp.set_waiting_for_subject(student_id, 'marks')
                    response_type = "subject_buttons"
                    options = subjects
                    response = "📝 Which subject's marks would you like to view?"
                else:
                    response = "No records found."
        except Exception as e:
            response = "⚠️ Marks data is unavailable. Please make sure you have run create_db.py to set up the latest database."

    # ── attendance ────────────────────────────────────────────────────
    elif intent == 'attendance':
        subject = extra_info.get('subject', '')
        if subject:
            conn = get_db()
            row = conn.execute(
                "SELECT * FROM attendance WHERE student_id=? AND lower(subject) LIKE ?",
                (student_id, f'%{subject.lower()}%')
            ).fetchone()
            conn.close()
            if row:
                attended = row["attended_classes"]
                total = row["total_classes"]
                percent = round((attended / total) * 100, 2)
                status = "Excellent! 🎉" if percent >= 85 else ("Good! ✓" if percent >= 75 else "Needs attention ⚠️")
                response = f"{status}\n\n📚 {row['subject']}\n• Attendance: {percent}%\n• Classes attended: {attended}/{total}\n• Classes missed: {total - attended}"
                if percent < 75:
                    needed = int(0.75 * total - attended) + 1
                    response += f"\n\n💡 Attend {needed} more classes to reach 75%"
            else:
                response = f"No attendance records found for '{subject}'."
        else:
            conn = get_db()
            rows = conn.execute("SELECT DISTINCT subject FROM attendance WHERE student_id=?", (student_id,)).fetchall()
            conn.close()
            subjects = [r["subject"] for r in rows]
            if subjects:
                nlp.set_waiting_for_subject(student_id, 'attendance')
                response_type = "subject_buttons"
                options = subjects
                response = "📊 Which subject's attendance would you like to check?"
            else:
                response = "No attendance records found."

    # ── eligibility ───────────────────────────────────────────────────
    elif intent == 'eligibility':
        subject = extra_info.get('subject', '')
        if subject:
            conn = get_db()
            row = conn.execute(
                "SELECT * FROM attendance WHERE student_id=? AND lower(subject) LIKE ?",
                (student_id, f'%{subject.lower()}%')
            ).fetchone()
            conn.close()
            if row:
                A, T, R = row["attended_classes"], row["total_classes"], row["remaining_classes"]
                percent = round((A / T) * 100, 2)
                needed = 0.75 * (T + R) - A
                if needed <= 0:
                    response = f"✅ Great news!\n\nYou are eligible for {row['subject']} exam.\nCurrent attendance: {percent}%"
                elif needed > R:
                    response = f"⚠️ Alert!\n\nNot possible to reach 75% in {row['subject']} with remaining classes.\nCurrent: {percent}% | Need: 75%\nPlease contact faculty."
                else:
                    response = f"📝 Eligibility Status — {row['subject']}\n\nCurrent attendance: {percent}%\nClasses remaining: {R}\n\n💡 Attend at least {int(needed) + 1} more classes to be eligible."
            else:
                response = f"No records found for '{subject}'."
        else:
            conn = get_db()
            rows = conn.execute("SELECT DISTINCT subject FROM attendance WHERE student_id=?", (student_id,)).fetchall()
            conn.close()
            subjects = [r["subject"] for r in rows]
            if subjects:
                nlp.set_waiting_for_subject(student_id, 'eligibility')
                response_type = "subject_buttons"
                options = subjects
                response = "✓ For which subject do you want to check eligibility?"
            else:
                response = "No records found."

    # ── faculty availability ──────────────────────────────────────────
    elif intent == 'ask_faculty':
        nlp.set_waiting_for_faculty(student_id)
        conn = get_db()
        rows = conn.execute("SELECT DISTINCT name FROM users WHERE role='faculty'").fetchall()
        conn.close()
        faculties = [r["name"] for r in rows]
        if faculties:
            response_type = "faculty_buttons"
            options = faculties
            response = "👨‍🏫 Which faculty's availability would you like to check?"
        else:
            response = "No faculty records found."

    elif intent == 'faculty_availability':
        faculty_name = extra_info.get('faculty_name', '')
        if faculty_name:
            conn = get_db()
            faculty = conn.execute(
                "SELECT * FROM users WHERE role='faculty' AND lower(name) LIKE ?",
                (f'%{faculty_name.lower()}%',)
            ).fetchone()

            if faculty:
                now = datetime.now()
                current_time = now.strftime("%H:%M")
                current_day = now.strftime("%A")

                slots = conn.execute(
                    "SELECT * FROM faculty_availability WHERE faculty_id=? AND day=? ORDER BY start_time",
                    (faculty["user_id"], current_day)
                ).fetchall()

                if not slots:
                    slots = conn.execute(
                        "SELECT * FROM faculty_availability WHERE faculty_id=? ORDER BY day, start_time",
                        (faculty["user_id"],)
                    ).fetchall()

                conn.close()

                if slots:
                    current_slot = None
                    next_available_slot = None
                    for slot in slots:
                        if slot["day"] == current_day:
                            if slot["start_time"] <= current_time <= slot["end_time"]:
                                current_slot = slot
                                break
                            elif slot["start_time"] > current_time and slot["status"] == "Available":
                                if next_available_slot is None:
                                    next_available_slot = slot

                    def get_room(faculty_name, day):
                        c2 = get_db()
                        r = c2.execute("SELECT room FROM timetable WHERE faculty=? AND day=? LIMIT 1", (faculty_name, day)).fetchone()
                        c2.close()
                        return r['room'] if r else "Faculty Room"

                    if current_slot:
                        if current_slot["status"] == "Available":
                            response = f"✅ {faculty['name']} is currently AVAILABLE\n\n"
                            response += f"📅 {current_slot['day']} | 🕐 {current_slot['start_time']} – {current_slot['end_time']}\n"
                            response += f"📍 Room: {get_room(faculty['name'], current_slot['day'])}"
                        else:
                            response = f"🔴 {faculty['name']} is currently BUSY\n\n"
                            response += f"📅 {current_slot['day']} | ⏰ {current_slot['start_time']} – {current_slot['end_time']}\n"
                            if next_available_slot:
                                response += f"\n💡 Next free slot: {next_available_slot['start_time']} – {next_available_slot['end_time']}\n"
                                response += f"📍 Room then: {get_room(faculty['name'], next_available_slot['day'])}"
                            else:
                                response += "\n💡 No more free slots today."
                    else:
                        if next_available_slot:
                            response = f"ℹ️ {faculty['name']} has no class right now.\n\n"
                            response += f"📅 Next available: {next_available_slot['start_time']} – {next_available_slot['end_time']}\n"
                            response += f"📍 Room: {get_room(faculty['name'], next_available_slot['day'])}"
                        else:
                            response = f"📋 {faculty['name']}'s Weekly Schedule:\n\n"
                            for slot in slots:
                                icon = "✅" if slot["status"] == "Available" else "🔴"
                                response += f"{icon} {slot['day']}: {slot['start_time']} – {slot['end_time']} ({slot['status']})\n"
                else:
                    conn.close()
                    response = f"No availability schedule found for {faculty['name']}."
            else:
                conn.close()
                c2 = get_db()
                fac_rows = c2.execute("SELECT DISTINCT name FROM users WHERE role='faculty'").fetchall()
                c2.close()
                faculties = [r["name"] for r in fac_rows]
                if faculties:
                    nlp.set_waiting_for_faculty(student_id)
                    response_type = "faculty_buttons"
                    options = faculties
                    response = f"Couldn't find '{faculty_name}'. Please select from the list:"
                else:
                    response = "No faculty records found."
        else:
            conn = get_db()
            rows = conn.execute("SELECT DISTINCT name FROM users WHERE role='faculty'").fetchall()
            conn.close()
            faculties = [r["name"] for r in rows]
            if faculties:
                nlp.set_waiting_for_faculty(student_id)
                response_type = "faculty_buttons"
                options = faculties
                response = "👨‍🏫 Which faculty's availability would you like to check?"
            else:
                response = "No faculty records found."

    # ── events ────────────────────────────────────────────────────────
    elif intent == 'events':
        conn = get_db()
        rows = conn.execute("SELECT * FROM events ORDER BY date LIMIT 5").fetchall()
        conn.close()
        if rows:
            response = f"📅 Upcoming Events ({len(rows)}):\n\n"
            for event in rows:
                response += f"• {event['title']}\n  📆 {event['date']}\n\n"
        else:
            response = "No upcoming events at the moment."

    # ── timetable ─────────────────────────────────────────────────────
    elif intent == 'timetable':
        conn = get_db()
        rows = conn.execute("SELECT * FROM timetable").fetchall()
        conn.close()
        if rows:
            response = "📚 Your Timetable:\n\n"
            current_day = None
            for entry in rows:
                if entry['day'] != current_day:
                    current_day = entry['day']
                    response += f"\n{current_day}:\n"
                response += f"  • {entry['subject']} | {entry['room']}\n"
        else:
            response = "No timetable found."

    else:
        response = nlp.get_response('not_understood')

    return jsonify({
        'response': response,
        'intent': intent,
        'type': response_type,
        'options': options,
        'timestamp': datetime.now().isoformat()
    })

# ---------------- REST ENDPOINTS ----------------
@app.route("/subjects")
def subjects():
    if "user_id" not in session:
        return redirect("/login")
    student_id = session["user_id"]
    conn = get_db()
    rows = conn.execute("SELECT DISTINCT subject FROM attendance WHERE student_id=?", (student_id,)).fetchall()
    conn.close()
    return jsonify([r["subject"] for r in rows])

@app.route("/attendance/<subject>")
def attendance(subject):
    if "user_id" not in session:
        return redirect("/login")
    student_id = session["user_id"]
    conn = get_db()
    row = conn.execute("SELECT * FROM attendance WHERE student_id=? AND lower(subject)=?", (student_id, subject.lower())).fetchone()
    conn.close()
    log_query(student_id, f"attendance {subject}")
    if not row:
        return jsonify({"error": "No data found"})
    percent = (row["attended_classes"] / row["total_classes"]) * 100
    return jsonify({"subject": row["subject"], "attendance": round(percent, 2)})

@app.route("/eligibility/<subject>")
def eligibility(subject):
    if "user_id" not in session:
        return redirect("/login")
    student_id = session["user_id"]
    conn = get_db()
    row = conn.execute("SELECT * FROM attendance WHERE student_id=? AND lower(subject)=?", (student_id, subject.lower())).fetchone()
    conn.close()
    log_query(student_id, f"eligibility {subject}")
    if not row:
        return jsonify({"error": "No data found"})
    A, T, R = row["attended_classes"], row["total_classes"], row["remaining_classes"]
    needed = 0.75 * (T + R) - A
    if needed <= 0:
        msg = "You are already eligible for the exam."
    elif needed > R:
        msg = "It is not possible to reach 75% with remaining classes."
    else:
        msg = f"You need to attend at least {int(needed) + 1} more classes."
    return jsonify({"subject": row["subject"], "result": msg})

@app.route("/events")
def events():
    conn = get_db()
    rows = conn.execute("SELECT * FROM events ORDER BY date LIMIT 10").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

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