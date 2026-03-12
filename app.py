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
                "Hey there! Ask me about attendance, events, or your schedule."
            ],
            'thanks': [
                "You're welcome! Anything else I can help with?",
                "Happy to help! Let me know if you need anything else.",
                "Glad I could assist! 😊"
            ],
            'help': [
                "I can help you with:\n• Check attendance for any subject\n• View exam eligibility\n• Show upcoming events\n• Display your timetable\n• Check faculty availability\n\nJust ask naturally or use the Quick Actions!",
                "Here's what I can do:\n✓ Attendance tracking\n✓ Exam eligibility check\n✓ Event listings\n✓ Timetable display\n✓ Faculty availability\n\nTry the Quick Actions on the left!"
            ],
            'not_understood': [
                "I'm not sure I understood that. Could you rephrase? I can help with attendance, events, timetable, eligibility, or faculty availability.",
                "I didn't catch that. Try asking about your attendance, upcoming events, class schedule, or faculty availability.",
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

        # Faculty availability
        if re.search(r'(faculty|professor|prof|teacher|staff|available|availability)', msg_lower):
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
        msg = re.sub(r'\b(attendance|eligibility|eligible|exam|subject)\b', '', msg, flags=re.IGNORECASE).strip()
        subjects = ['dbms', 'physics', 'maths', 'chemistry', 'biology', 'english', 'os', 'data structures', 'web']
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
        self.conversation_state[user_id] = {
            'waiting_for_subject': True,
            'action_type': action_type
        }

    def set_waiting_for_faculty(self, user_id):
        self.conversation_state[user_id] = {
            'waiting_for_faculty': True
        }

    def get_response(self, intent):
        if intent in self.responses:
            return random.choice(self.responses[intent])
        return random.choice(self.responses['not_understood'])

nlp = EnhancedNLP()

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

# ---------------- API: GET SUBJECTS ----------------
@app.route("/api/subjects")
def api_subjects():
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    student_id = session["user_id"]
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT subject FROM attendance WHERE student_id=?",
        (student_id,)
    ).fetchall()
    conn.close()
    return jsonify([r["subject"] for r in rows])

# ---------------- API: GET FACULTIES ----------------
@app.route("/api/faculties")
def api_faculties():
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT name FROM users WHERE role='faculty'"
    ).fetchall()
    conn.close()
    return jsonify([r["name"] for r in rows])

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
    intent, extra_info = nlp.detect_intent(message, student_id)
    log_query(student_id, message)

    response = ""
    response_type = "text"
    options = []

    if intent == 'greeting':
        response = nlp.get_response('greeting')

    elif intent == 'thanks':
        response = nlp.get_response('thanks')

    elif intent == 'help':
        response = nlp.get_response('help')

    elif intent == 'ask_subject':
        action_type = extra_info.get('action_type')
        nlp.set_waiting_for_subject(student_id, action_type)

        conn = get_db()
        rows = conn.execute(
            "SELECT DISTINCT subject FROM attendance WHERE student_id=?",
            (student_id,)
        ).fetchall()
        conn.close()

        subjects = [r["subject"] for r in rows]

        if subjects:
            response_type = "subject_buttons"
            options = subjects
            if action_type == 'attendance':
                response = "📊 Which subject's attendance would you like to check?"
            else:
                response = "✓ For which subject do you want to check eligibility?"
        else:
            response = "No records found in the system."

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

                if percent >= 85:
                    status = "Excellent! 🎉"
                elif percent >= 75:
                    status = "Good! ✓"
                else:
                    status = "Needs attention ⚠️"

                response = f"{status}\n\n"
                response += f"📚 {row['subject']}\n"
                response += f"• Attendance: {percent}%\n"
                response += f"• Classes attended: {attended}/{total}\n"
                response += f"• Classes missed: {total - attended}"

                if percent < 75:
                    needed = int(0.75 * total - attended) + 1
                    response += f"\n\n💡 Attend {needed} more classes to reach 75%"
            else:
                response = f"I couldn't find attendance records for '{subject}'. Please check the subject name."
        else:
            conn = get_db()
            rows = conn.execute(
                "SELECT DISTINCT subject FROM attendance WHERE student_id=?",
                (student_id,)
            ).fetchall()
            conn.close()
            subjects = [r["subject"] for r in rows]
            if subjects:
                nlp.set_waiting_for_subject(student_id, 'attendance')
                response_type = "subject_buttons"
                options = subjects
                response = "📊 Which subject's attendance would you like to check?"
            else:
                response = "No attendance records found."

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
                A = row["attended_classes"]
                T = row["total_classes"]
                R = row["remaining_classes"]
                percent = round((A / T) * 100, 2)
                needed = 0.75 * (T + R) - A

                if needed <= 0:
                    response = f"✅ Great news!\n\nYou are eligible for {row['subject']} exam.\nCurrent attendance: {percent}%"
                elif needed > R:
                    response = f"⚠️ Alert!\n\nIt's not possible to reach 75% in {row['subject']} with remaining classes.\nCurrent: {percent}% | Need: 75%\nPlease contact faculty."
                else:
                    response = f"📝 Eligibility Status - {row['subject']}\n\nCurrent attendance: {percent}%\nClasses remaining: {R}\n\n💡 You need to attend at least {int(needed) + 1} more classes to be eligible."
            else:
                response = f"I couldn't find records for '{subject}'."
        else:
            conn = get_db()
            rows = conn.execute(
                "SELECT DISTINCT subject FROM attendance WHERE student_id=?",
                (student_id,)
            ).fetchall()
            conn.close()
            subjects = [r["subject"] for r in rows]
            if subjects:
                nlp.set_waiting_for_subject(student_id, 'eligibility')
                response_type = "subject_buttons"
                options = subjects
                response = "✓ For which subject do you want to check eligibility?"
            else:
                response = "No records found."

    elif intent == 'ask_faculty':
        nlp.set_waiting_for_faculty(student_id)
        conn = get_db()
        rows = conn.execute(
            "SELECT DISTINCT name FROM users WHERE role='faculty'"
        ).fetchall()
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

            # Find faculty user_id by name (case-insensitive partial match)
            faculty = conn.execute(
                "SELECT * FROM users WHERE role='faculty' AND lower(name) LIKE ?",
                (f'%{faculty_name.lower()}%',)
            ).fetchone()

            if faculty:
                now = datetime.now()
                current_time = now.strftime("%H:%M")
                current_day = now.strftime("%A")

                # Get today's schedule for this faculty
                slots = conn.execute(
                    "SELECT * FROM faculty_availability WHERE faculty_id=? AND day=? ORDER BY start_time",
                    (faculty["user_id"], current_day)
                ).fetchall()

                if not slots:
                    # Check all days if no entry for today
                    slots = conn.execute(
                        "SELECT * FROM faculty_availability WHERE faculty_id=? ORDER BY day, start_time",
                        (faculty["user_id"],)
                    ).fetchall()

                conn.close()

                if slots:
                    # Find current status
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

                    # Get room from timetable if busy
                    timetable_room = conn if False else None

                    if current_slot:
                        if current_slot["status"] == "Available":
                            response = f"✅ {faculty['name']} is currently AVAILABLE\n\n"
                            response += f"📅 Day: {current_slot['day']}\n"
                            response += f"🕐 Available from {current_slot['start_time']} to {current_slot['end_time']}\n"

                            # Try to get room from timetable
                            conn2 = get_db()
                            room_row = conn2.execute(
                                "SELECT room FROM timetable WHERE faculty=? AND day=? LIMIT 1",
                                (faculty["name"], current_slot["day"])
                            ).fetchone()
                            conn2.close()
                            if room_row:
                                response += f"📍 Room: {room_row['room']}"
                            else:
                                response += f"📍 Location: Faculty Room / Department"
                        else:
                            response = f"🔴 {faculty['name']} is currently BUSY\n\n"
                            response += f"📅 Day: {current_slot['day']}\n"
                            response += f"⏰ Busy from {current_slot['start_time']} to {current_slot['end_time']}\n"

                            if next_available_slot:
                                response += f"\n💡 Next available: {next_available_slot['start_time']} – {next_available_slot['end_time']}\n"

                                conn2 = get_db()
                                room_row = conn2.execute(
                                    "SELECT room FROM timetable WHERE faculty=? AND day=? LIMIT 1",
                                    (faculty["name"], next_available_slot["day"])
                                ).fetchone()
                                conn2.close()
                                if room_row:
                                    response += f"📍 Room at that time: {room_row['room']}"
                            else:
                                response += "\n💡 No more available slots today."
                    else:
                        # Not currently in any slot - might be free
                        if next_available_slot:
                            response = f"ℹ️ {faculty['name']} has no class right now.\n\n"
                            response += f"📅 Next available slot today:\n"
                            response += f"🕐 {next_available_slot['start_time']} – {next_available_slot['end_time']}\n"

                            conn2 = get_db()
                            room_row = conn2.execute(
                                "SELECT room FROM timetable WHERE faculty=? AND day=? LIMIT 1",
                                (faculty["name"], next_available_slot["day"])
                            ).fetchone()
                            conn2.close()
                            if room_row:
                                response += f"📍 Room: {room_row['room']}"
                        else:
                            # Show full weekly schedule
                            response = f"📋 {faculty['name']}'s Availability Schedule:\n\n"
                            for slot in slots:
                                status_icon = "✅" if slot["status"] == "Available" else "🔴"
                                response += f"{status_icon} {slot['day']}: {slot['start_time']} – {slot['end_time']} ({slot['status']})\n"
                else:
                    conn.close()
                    response = f"No availability schedule found for {faculty['name']}. Please contact the department directly."
            else:
                conn.close()
                # Show list of available faculties
                conn2 = get_db()
                fac_rows = conn2.execute(
                    "SELECT DISTINCT name FROM users WHERE role='faculty'"
                ).fetchall()
                conn2.close()
                faculties = [r["name"] for r in fac_rows]
                if faculties:
                    nlp.set_waiting_for_faculty(student_id)
                    response_type = "faculty_buttons"
                    options = faculties
                    response = f"I couldn't find '{faculty_name}'. Please select from the list:"
                else:
                    response = "No faculty records found."
        else:
            conn = get_db()
            rows = conn.execute(
                "SELECT DISTINCT name FROM users WHERE role='faculty'"
            ).fetchall()
            conn.close()
            faculties = [r["name"] for r in rows]
            if faculties:
                nlp.set_waiting_for_faculty(student_id)
                response_type = "faculty_buttons"
                options = faculties
                response = "👨‍🏫 Which faculty's availability would you like to check?"
            else:
                response = "No faculty records found."

    elif intent == 'events':
        conn = get_db()
        rows = conn.execute(
            "SELECT * FROM events ORDER BY date LIMIT 5"
        ).fetchall()
        conn.close()
        if rows:
            response = f"📅 Upcoming Events ({len(rows)}):\n\n"
            for event in rows:
                response += f"• {event['title']}\n"
                response += f"  📆 {event['date']}\n\n"
        else:
            response = "No upcoming events at the moment."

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
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM attendance WHERE student_id=? AND lower(subject)=?",
        (student_id, subject.lower())
    ).fetchone()
    conn.close()
    log_query(student_id, f"attendance {subject}")
    if not row:
        return jsonify({"error": "No data found"})
    percent = (row["attended_classes"] / row["total_classes"]) * 100
    return jsonify({"subject": row["subject"], "attendance": round(percent, 2)})

# ---------------- SUBJECT ELIGIBILITY ----------------
@app.route("/eligibility/<subject>")
def eligibility(subject):
    if "user_id" not in session:
        return redirect("/login")
    student_id = session["user_id"]
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM attendance WHERE student_id=? AND lower(subject)=?",
        (student_id, subject.lower())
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
    return jsonify({"subject": row["subject"], "result": msg})

# ---------------- EVENTS ----------------
@app.route("/events")
def events():
    conn = get_db()
    rows = conn.execute("SELECT * FROM events ORDER BY date LIMIT 10").fetchall()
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