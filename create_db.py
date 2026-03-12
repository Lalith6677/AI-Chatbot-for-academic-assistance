import sqlite3
from datetime import datetime

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# ──────────────────────────────────────────
#  DROP EXISTING TABLES (fresh start)
# ──────────────────────────────────────────
cursor.executescript("""
    DROP TABLE IF EXISTS users;
    DROP TABLE IF EXISTS attendance;
    DROP TABLE IF EXISTS subjects;
    DROP TABLE IF EXISTS timetable;
    DROP TABLE IF EXISTS events;
    DROP TABLE IF EXISTS faculty_availability;
    DROP TABLE IF EXISTS logs;
""")

# ──────────────────────────────────────────
#  CREATE TABLES
# ──────────────────────────────────────────
cursor.executescript("""

CREATE TABLE users (
    user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    role        TEXT    NOT NULL,   -- 'student' | 'faculty' | 'staff'
    department  TEXT,
    year        INTEGER,
    email       TEXT    UNIQUE,
    password    TEXT
);

CREATE TABLE subjects (
    subject_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT NOT NULL,
    faculty      TEXT,
    department   TEXT
);

CREATE TABLE attendance (
    attendance_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id        INTEGER NOT NULL,
    subject           TEXT    NOT NULL,
    subject_id        INTEGER,
    total_classes     INTEGER DEFAULT 0,
    attended_classes  INTEGER DEFAULT 0,
    remaining_classes INTEGER DEFAULT 0,
    FOREIGN KEY (student_id)  REFERENCES users(user_id),
    FOREIGN KEY (subject_id)  REFERENCES subjects(subject_id)
);

CREATE INDEX idx_student  ON attendance(student_id);
CREATE INDEX idx_subject  ON attendance(subject);

CREATE TABLE timetable (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    day     TEXT,
    period  INTEGER,
    subject TEXT,
    faculty TEXT,
    room    TEXT
);

CREATE TABLE events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT,
    description TEXT,
    date        TEXT,
    department  TEXT
);

CREATE TABLE faculty_availability (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    faculty_id INTEGER NOT NULL,
    day        TEXT    NOT NULL,
    start_time TEXT    NOT NULL,
    end_time   TEXT    NOT NULL,
    status     TEXT    NOT NULL,   -- 'Available' | 'Busy'
    FOREIGN KEY (faculty_id) REFERENCES users(user_id)
);

CREATE TABLE logs (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    query   TEXT,
    time    TEXT
);

""")

# ──────────────────────────────────────────
#  USERS
#  Roles: student | faculty | staff
# ──────────────────────────────────────────
users = [
    # ---------- STUDENTS ----------
    # (name, role, department, year, email, password)
    ("Sudeep",  "student", "CSE", 2, "sudeep.stu@gmail.com",  "123"),
    ("Lalith",  "student", "CSE", 2, "lalith.stu@gmail.com",  "123"),
    ("Hankith", "student", "CSE", 2, "hankith.stu@gmail.com", "123"),
    ("Harish",  "student", "ECE", 2, "harish.stu@gmail.com",  "123"),

    # ---------- FACULTY ----------
    ("Dr. Meena",   "faculty", "CSE", None, "meena.fac@gmail.com",  "123"),
    ("Prof. Kumar", "faculty", "ECE", None, "kumar.fac@gmail.com",  "123"),
    ("Dr. Priya",   "faculty", "CSE", None, "priya.fac@gmail.com",  "123"),
    ("Prof. Rajan", "faculty", "ECE", None, "rajan.fac@gmail.com",  "123"),

    # ---------- STAFF ----------
    ("Admin Ravi", "staff", "Administration", None, "ravi.admin@gmail.com", "admin123"),
]

cursor.executemany(
    "INSERT INTO users (name, role, department, year, email, password) VALUES (?,?,?,?,?,?)",
    users
)

# fetch user_ids after insert
cursor.execute("SELECT user_id, name, role FROM users")
all_users = cursor.fetchall()

student_ids = {row[1]: row[0] for row in all_users if row[2] == "student"}
faculty_ids = {row[1]: row[0] for row in all_users if row[2] == "faculty"}

# ──────────────────────────────────────────
#  SUBJECTS
# ──────────────────────────────────────────
subjects_data = [
    ("DBMS",            "Dr. Meena",   "CSE"),
    ("Maths",           "Prof. Kumar", "CSE"),
    ("Physics",         "Dr. Meena",   "CSE"),
    ("Data Structures", "Dr. Priya",   "CSE"),
    ("Networks",        "Prof. Rajan", "ECE"),
    ("Electronics",     "Prof. Rajan", "ECE"),
]

cursor.executemany(
    "INSERT INTO subjects (subject_name, faculty, department) VALUES (?,?,?)",
    subjects_data
)

cursor.execute("SELECT subject_id, subject_name FROM subjects")
subj_map = {row[1]: row[0] for row in cursor.fetchall()}

# ──────────────────────────────────────────
#  ATTENDANCE
#  Fields: student_id, subject, subject_id,
#          total_classes, attended_classes, remaining_classes
# ──────────────────────────────────────────
attendance_data = [

    # ── Sudeep (CSE) ──
    (student_ids["Sudeep"], "DBMS",            subj_map["DBMS"],            30, 27, 10),
    (student_ids["Sudeep"], "Maths",           subj_map["Maths"],           28, 18, 12),
    (student_ids["Sudeep"], "Physics",         subj_map["Physics"],         25, 24, 8),
    (student_ids["Sudeep"], "Data Structures", subj_map["Data Structures"], 30, 22, 10),

    # ── Lalith (CSE) ──
    (student_ids["Lalith"], "DBMS",            subj_map["DBMS"],            30, 20, 10),
    (student_ids["Lalith"], "Maths",           subj_map["Maths"],           28, 26, 12),
    (student_ids["Lalith"], "Physics",         subj_map["Physics"],         25, 15, 8),
    (student_ids["Lalith"], "Data Structures", subj_map["Data Structures"], 30, 29, 10),

    # ── Hankith (CSE) ──
    (student_ids["Hankith"], "DBMS",            subj_map["DBMS"],            30, 30, 10),
    (student_ids["Hankith"], "Maths",           subj_map["Maths"],           28, 21, 12),
    (student_ids["Hankith"], "Physics",         subj_map["Physics"],         25, 19, 8),
    (student_ids["Hankith"], "Data Structures", subj_map["Data Structures"], 30, 25, 10),

    # ── Harish (ECE) ──
    (student_ids["Harish"], "Networks",    subj_map["Networks"],    30, 28, 10),
    (student_ids["Harish"], "Electronics", subj_map["Electronics"], 28, 17, 12),
    (student_ids["Harish"], "Maths",       subj_map["Maths"],       28, 23, 12),
]

cursor.executemany(
    """INSERT INTO attendance
       (student_id, subject, subject_id, total_classes, attended_classes, remaining_classes)
       VALUES (?,?,?,?,?,?)""",
    attendance_data
)

# ──────────────────────────────────────────
#  TIMETABLE
#  (day, period, subject, faculty, room)
# ──────────────────────────────────────────
timetable_data = [
    ("Monday",    1, "DBMS",            "Dr. Meena",   "A101"),
    ("Monday",    2, "Maths",           "Prof. Kumar", "B201"),
    ("Monday",    3, "Data Structures", "Dr. Priya",   "A103"),
    ("Tuesday",   1, "Physics",         "Dr. Meena",   "A102"),
    ("Tuesday",   2, "Networks",        "Prof. Rajan", "C301"),
    ("Tuesday",   3, "Electronics",     "Prof. Rajan", "C302"),
    ("Wednesday", 1, "DBMS",            "Dr. Meena",   "A101"),
    ("Wednesday", 2, "Maths",           "Prof. Kumar", "B201"),
    ("Wednesday", 3, "Data Structures", "Dr. Priya",   "A103"),
    ("Thursday",  1, "Physics",         "Dr. Meena",   "A102"),
    ("Thursday",  2, "Networks",        "Prof. Rajan", "C301"),
    ("Thursday",  3, "Maths",           "Prof. Kumar", "B201"),
    ("Friday",    1, "Data Structures", "Dr. Priya",   "A103"),
    ("Friday",    2, "Electronics",     "Prof. Rajan", "C302"),
    ("Friday",    3, "DBMS",            "Dr. Meena",   "A101"),
]

cursor.executemany(
    "INSERT INTO timetable (day, period, subject, faculty, room) VALUES (?,?,?,?,?)",
    timetable_data
)

# ──────────────────────────────────────────
#  EVENTS
#  (title, description, date, department)
# ──────────────────────────────────────────
events_data = [
    ("Tech Fest",             "Annual Technical Festival",   "2026-03-10", "CSE"),
    ("AI Workshop",           "Intro to AI and ML",          "2026-03-15", "ECE"),
    ("Annual Literary Fest",  "Annual Literary Fest",        "2026-03-20", "All"),
    ("Sports Day",            "College Sports Event",        "2026-03-25", "All"),
    ("Hackathon 2026",        "24-hour coding competition",  "2026-04-05", "CSE"),
    ("Electronics Expo",      "Student project showcase",    "2026-04-12", "ECE"),
    ("Alumni Meet",           "Annual alumni gathering",     "2026-04-20", "All"),
]

cursor.executemany(
    "INSERT INTO events (title, description, date, department) VALUES (?,?,?,?)",
    events_data
)

# ──────────────────────────────────────────
#  FACULTY AVAILABILITY
#  status: 'Available' | 'Busy'
#
#  Logic used in app.py:
#    current_time between start_time & end_time → current status
#    status = 'Available' → faculty is free in that slot
#    status = 'Busy'      → faculty is teaching / occupied
# ──────────────────────────────────────────
availability_data = [

    # ── Dr. Meena (CSE) ──
    (faculty_ids["Dr. Meena"], "Monday",    "08:00", "09:00", "Available"),
    (faculty_ids["Dr. Meena"], "Monday",    "09:00", "10:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Monday",    "10:00", "11:00", "Available"),
    (faculty_ids["Dr. Meena"], "Monday",    "11:00", "13:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Tuesday",   "08:00", "09:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Tuesday",   "09:00", "10:30", "Available"),
    (faculty_ids["Dr. Meena"], "Tuesday",   "10:30", "12:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Wednesday", "08:00", "09:30", "Available"),
    (faculty_ids["Dr. Meena"], "Wednesday", "09:30", "11:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Wednesday", "11:00", "13:00", "Available"),
    (faculty_ids["Dr. Meena"], "Thursday",  "08:00", "10:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Thursday",  "10:00", "12:00", "Available"),
    (faculty_ids["Dr. Meena"], "Friday",    "09:00", "11:00", "Busy"),
    (faculty_ids["Dr. Meena"], "Friday",    "11:00", "13:00", "Available"),

    # ── Prof. Kumar (ECE) ──
    (faculty_ids["Prof. Kumar"], "Monday",    "08:00", "10:00", "Busy"),
    (faculty_ids["Prof. Kumar"], "Monday",    "10:00", "11:00", "Available"),
    (faculty_ids["Prof. Kumar"], "Monday",    "11:00", "13:00", "Busy"),
    (faculty_ids["Prof. Kumar"], "Tuesday",   "08:00", "09:00", "Available"),
    (faculty_ids["Prof. Kumar"], "Tuesday",   "09:00", "11:00", "Busy"),
    (faculty_ids["Prof. Kumar"], "Tuesday",   "11:00", "13:00", "Available"),
    (faculty_ids["Prof. Kumar"], "Wednesday", "08:00", "10:00", "Busy"),
    (faculty_ids["Prof. Kumar"], "Wednesday", "10:00", "12:00", "Available"),
    (faculty_ids["Prof. Kumar"], "Thursday",  "08:00", "09:30", "Available"),
    (faculty_ids["Prof. Kumar"], "Thursday",  "09:30", "11:30", "Busy"),
    (faculty_ids["Prof. Kumar"], "Thursday",  "11:30", "13:00", "Available"),
    (faculty_ids["Prof. Kumar"], "Friday",    "08:00", "10:00", "Available"),
    (faculty_ids["Prof. Kumar"], "Friday",    "10:00", "12:00", "Busy"),

    # ── Dr. Priya (CSE) ──
    (faculty_ids["Dr. Priya"], "Monday",    "08:00", "09:30", "Busy"),
    (faculty_ids["Dr. Priya"], "Monday",    "09:30", "11:00", "Available"),
    (faculty_ids["Dr. Priya"], "Monday",    "11:00", "13:00", "Busy"),
    (faculty_ids["Dr. Priya"], "Tuesday",   "08:00", "10:00", "Available"),
    (faculty_ids["Dr. Priya"], "Tuesday",   "10:00", "12:00", "Busy"),
    (faculty_ids["Dr. Priya"], "Wednesday", "08:00", "09:00", "Busy"),
    (faculty_ids["Dr. Priya"], "Wednesday", "09:00", "11:00", "Available"),
    (faculty_ids["Dr. Priya"], "Wednesday", "11:00", "13:00", "Busy"),
    (faculty_ids["Dr. Priya"], "Thursday",  "08:00", "10:00", "Available"),
    (faculty_ids["Dr. Priya"], "Thursday",  "10:00", "12:00", "Busy"),
    (faculty_ids["Dr. Priya"], "Friday",    "08:00", "10:00", "Busy"),
    (faculty_ids["Dr. Priya"], "Friday",    "10:00", "12:00", "Available"),
    (faculty_ids["Dr. Priya"], "Friday",    "12:00", "13:00", "Busy"),

    # ── Prof. Rajan (ECE) ──
    (faculty_ids["Prof. Rajan"], "Monday",    "08:00", "10:00", "Available"),
    (faculty_ids["Prof. Rajan"], "Monday",    "10:00", "12:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Tuesday",   "08:00", "09:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Tuesday",   "09:00", "11:00", "Available"),
    (faculty_ids["Prof. Rajan"], "Tuesday",   "11:00", "13:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Wednesday", "08:00", "10:00", "Available"),
    (faculty_ids["Prof. Rajan"], "Wednesday", "10:00", "12:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Thursday",  "08:00", "09:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Thursday",  "09:00", "11:00", "Available"),
    (faculty_ids["Prof. Rajan"], "Thursday",  "11:00", "13:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Friday",    "08:00", "10:00", "Busy"),
    (faculty_ids["Prof. Rajan"], "Friday",    "10:00", "12:00", "Available"),
    (faculty_ids["Prof. Rajan"], "Friday",    "12:00", "13:00", "Busy"),
]

cursor.executemany(
    """INSERT INTO faculty_availability (faculty_id, day, start_time, end_time, status)
       VALUES (?,?,?,?,?)""",
    availability_data
)

# ──────────────────────────────────────────
#  COMMIT & CLOSE
# ──────────────────────────────────────────
conn.commit()
conn.close()

# ──────────────────────────────────────────
#  VERIFY
# ──────────────────────────────────────────
conn = sqlite3.connect("database.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

print("=" * 50)
print("✅  DATABASE CREATED SUCCESSFULLY")
print("=" * 50)

print("\n👤 USERS:")
for row in c.execute("SELECT user_id, name, role, department, email FROM users"):
    print(f"  [{row['user_id']}] {row['name']:<15} | {row['role']:<8} | {row['department']:<15} | {row['email']}")

print("\n📚 SUBJECTS:")
for row in c.execute("SELECT * FROM subjects"):
    print(f"  [{row['subject_id']}] {row['subject_name']:<18} | {row['faculty']:<15} | {row['department']}")

print("\n📊 ATTENDANCE (sample — Sudeep):")
sudeep_id = c.execute("SELECT user_id FROM users WHERE name='Sudeep'").fetchone()['user_id']
for row in c.execute("SELECT subject, total_classes, attended_classes, remaining_classes FROM attendance WHERE student_id=?", (sudeep_id,)):
    pct = round(row['attended_classes'] / row['total_classes'] * 100, 1)
    print(f"  {row['subject']:<18} | {row['attended_classes']}/{row['total_classes']} ({pct}%) | Remaining: {row['remaining_classes']}")

print("\n🗓️  TIMETABLE:")
for row in c.execute("SELECT day, period, subject, faculty, room FROM timetable ORDER BY day, period"):
    print(f"  {row['day']:<12} | P{row['period']} | {row['subject']:<18} | {row['faculty']:<15} | {row['room']}")

print("\n📅 EVENTS:")
for row in c.execute("SELECT title, date, department FROM events ORDER BY date"):
    print(f"  {row['date']} | {row['title']:<25} | {row['department']}")

print("\n👨‍🏫 FACULTY AVAILABILITY (sample — Dr. Meena, Monday):")
meena_id = c.execute("SELECT user_id FROM users WHERE name='Dr. Meena'").fetchone()['user_id']
for row in c.execute("SELECT day, start_time, end_time, status FROM faculty_availability WHERE faculty_id=? AND day='Monday'", (meena_id,)):
    icon = "✅" if row['status'] == "Available" else "🔴"
    print(f"  {icon} {row['day']:<12} | {row['start_time']} – {row['end_time']} | {row['status']}")

print("\n" + "=" * 50)
print("🚀  Run:  python app.py")
print("    Login with any student email, password: 123")
print("=" * 50)

conn.close()
