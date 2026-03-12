import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.executescript("""
    DROP TABLE IF EXISTS users;
    DROP TABLE IF EXISTS attendance;
    DROP TABLE IF EXISTS subjects;
    DROP TABLE IF EXISTS timetable;
    DROP TABLE IF EXISTS events;
    DROP TABLE IF EXISTS faculty_availability;
    DROP TABLE IF EXISTS logs;
    DROP TABLE IF EXISTS internal_marks;
    DROP TABLE IF EXISTS notifications;
""")

cursor.executescript("""

CREATE TABLE users (
    user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    role        TEXT    NOT NULL,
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
    FOREIGN KEY (student_id) REFERENCES users(user_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
);

CREATE INDEX idx_student ON attendance(student_id);
CREATE INDEX idx_subject ON attendance(subject);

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
    status     TEXT    NOT NULL,
    FOREIGN KEY (faculty_id) REFERENCES users(user_id)
);

CREATE TABLE internal_marks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    subject    TEXT    NOT NULL,
    subject_id INTEGER,
    test_name  TEXT    NOT NULL,
    max_marks  INTEGER NOT NULL,
    obtained   INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES users(user_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
);

CREATE TABLE notifications (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    message     TEXT    NOT NULL,
    type        TEXT    DEFAULT 'general',
    department  TEXT    DEFAULT 'All',
    created_at  TEXT    NOT NULL
);

CREATE TABLE logs (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    query   TEXT,
    time    TEXT
);

""")

# USERS
users = [
    ("Sudeep",      "student", "CSE", 2,    "sudeep.stu@gmail.com",  "123"),
    ("Lalith",      "student", "CSE", 2,    "lalith.stu@gmail.com",  "123"),
    ("Hankith",     "student", "CSE", 2,    "hankith.stu@gmail.com", "123"),
    ("Harish",      "student", "ECE", 2,    "harish.stu@gmail.com",  "123"),
    ("Dr. Meena",   "faculty", "CSE", None, "meena.fac@gmail.com",   "123"),
    ("Prof. Kumar", "faculty", "ECE", None, "kumar.fac@gmail.com",   "123"),
    ("Dr. Priya",   "faculty", "CSE", None, "priya.fac@gmail.com",   "123"),
    ("Prof. Rajan", "faculty", "ECE", None, "rajan.fac@gmail.com",   "123"),
    ("Admin Ravi",  "staff",   "Administration", None, "ravi.admin@gmail.com", "admin123"),
]
cursor.executemany(
    "INSERT INTO users (name, role, department, year, email, password) VALUES (?,?,?,?,?,?)",
    users
)
cursor.execute("SELECT user_id, name, role FROM users")
all_users = cursor.fetchall()
student_ids = {r[1]: r[0] for r in all_users if r[2] == "student"}
faculty_ids = {r[1]: r[0] for r in all_users if r[2] == "faculty"}

# SUBJECTS
subjects_data = [
    ("DBMS",            "Dr. Meena",   "CSE"),
    ("Maths",           "Prof. Kumar", "CSE"),
    ("Physics",         "Dr. Meena",   "CSE"),
    ("Data Structures", "Dr. Priya",   "CSE"),
    ("Networks",        "Prof. Rajan", "ECE"),
    ("Electronics",     "Prof. Rajan", "ECE"),
]
cursor.executemany("INSERT INTO subjects (subject_name, faculty, department) VALUES (?,?,?)", subjects_data)
cursor.execute("SELECT subject_id, subject_name FROM subjects")
subj_map = {r[1]: r[0] for r in cursor.fetchall()}

# ATTENDANCE
attendance_data = [
    (student_ids["Sudeep"],  "DBMS",            subj_map["DBMS"],            30, 27, 10),
    (student_ids["Sudeep"],  "Maths",           subj_map["Maths"],           28, 18, 12),
    (student_ids["Sudeep"],  "Physics",         subj_map["Physics"],         25, 24,  8),
    (student_ids["Sudeep"],  "Data Structures", subj_map["Data Structures"], 30, 22, 10),
    (student_ids["Lalith"],  "DBMS",            subj_map["DBMS"],            30, 20, 10),
    (student_ids["Lalith"],  "Maths",           subj_map["Maths"],           28, 26, 12),
    (student_ids["Lalith"],  "Physics",         subj_map["Physics"],         25, 15,  8),
    (student_ids["Lalith"],  "Data Structures", subj_map["Data Structures"], 30, 29, 10),
    (student_ids["Hankith"], "DBMS",            subj_map["DBMS"],            30, 30, 10),
    (student_ids["Hankith"], "Maths",           subj_map["Maths"],           28, 21, 12),
    (student_ids["Hankith"], "Physics",         subj_map["Physics"],         25, 19,  8),
    (student_ids["Hankith"], "Data Structures", subj_map["Data Structures"], 30, 25, 10),
    (student_ids["Harish"],  "Networks",        subj_map["Networks"],        30, 28, 10),
    (student_ids["Harish"],  "Electronics",     subj_map["Electronics"],     28, 17, 12),
    (student_ids["Harish"],  "Maths",           subj_map["Maths"],           28, 23, 12),
]
cursor.executemany(
    "INSERT INTO attendance (student_id, subject, subject_id, total_classes, attended_classes, remaining_classes) VALUES (?,?,?,?,?,?)",
    attendance_data
)

# TIMETABLE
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
cursor.executemany("INSERT INTO timetable (day, period, subject, faculty, room) VALUES (?,?,?,?,?)", timetable_data)

# EVENTS
events_data = [
    ("Tech Fest",            "Annual Technical Festival",  "2026-03-10", "CSE"),
    ("AI Workshop",          "Intro to AI and ML",         "2026-03-15", "ECE"),
    ("Annual Literary Fest", "Annual Literary Fest",       "2026-03-20", "All"),
    ("Sports Day",           "College Sports Event",       "2026-03-25", "All"),
    ("Hackathon 2026",       "24-hour coding competition", "2026-04-05", "CSE"),
    ("Electronics Expo",     "Student project showcase",   "2026-04-12", "ECE"),
    ("Alumni Meet",          "Annual alumni gathering",    "2026-04-20", "All"),
]
cursor.executemany("INSERT INTO events (title, description, date, department) VALUES (?,?,?,?)", events_data)

# FACULTY AVAILABILITY
availability_data = [
    (faculty_ids["Dr. Meena"],   "Monday",    "08:00", "09:00", "Available"),
    (faculty_ids["Dr. Meena"],   "Monday",    "09:00", "10:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Monday",    "10:00", "11:00", "Available"),
    (faculty_ids["Dr. Meena"],   "Monday",    "11:00", "13:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Tuesday",   "08:00", "09:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Tuesday",   "09:00", "10:30", "Available"),
    (faculty_ids["Dr. Meena"],   "Tuesday",   "10:30", "12:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Wednesday", "08:00", "09:30", "Available"),
    (faculty_ids["Dr. Meena"],   "Wednesday", "09:30", "11:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Wednesday", "11:00", "13:00", "Available"),
    (faculty_ids["Dr. Meena"],   "Thursday",  "08:00", "10:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Thursday",  "10:00", "12:00", "Available"),
    (faculty_ids["Dr. Meena"],   "Friday",    "09:00", "11:00", "Busy"),
    (faculty_ids["Dr. Meena"],   "Friday",    "11:00", "13:00", "Available"),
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
    (faculty_ids["Dr. Priya"],   "Monday",    "08:00", "09:30", "Busy"),
    (faculty_ids["Dr. Priya"],   "Monday",    "09:30", "11:00", "Available"),
    (faculty_ids["Dr. Priya"],   "Monday",    "11:00", "13:00", "Busy"),
    (faculty_ids["Dr. Priya"],   "Tuesday",   "08:00", "10:00", "Available"),
    (faculty_ids["Dr. Priya"],   "Tuesday",   "10:00", "12:00", "Busy"),
    (faculty_ids["Dr. Priya"],   "Wednesday", "08:00", "09:00", "Busy"),
    (faculty_ids["Dr. Priya"],   "Wednesday", "09:00", "11:00", "Available"),
    (faculty_ids["Dr. Priya"],   "Wednesday", "11:00", "13:00", "Busy"),
    (faculty_ids["Dr. Priya"],   "Thursday",  "08:00", "10:00", "Available"),
    (faculty_ids["Dr. Priya"],   "Thursday",  "10:00", "12:00", "Busy"),
    (faculty_ids["Dr. Priya"],   "Friday",    "08:00", "10:00", "Busy"),
    (faculty_ids["Dr. Priya"],   "Friday",    "10:00", "12:00", "Available"),
    (faculty_ids["Dr. Priya"],   "Friday",    "12:00", "13:00", "Busy"),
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
    "INSERT INTO faculty_availability (faculty_id, day, start_time, end_time, status) VALUES (?,?,?,?,?)",
    availability_data
)

# INTERNAL MARKS
marks_data = [
    # Sudeep
    (student_ids["Sudeep"], "DBMS",            subj_map["DBMS"],            "IA1",        30, 26),
    (student_ids["Sudeep"], "DBMS",            subj_map["DBMS"],            "IA2",        30, 24),
    (student_ids["Sudeep"], "DBMS",            subj_map["DBMS"],            "Assignment",  10,  9),
    (student_ids["Sudeep"], "DBMS",            subj_map["DBMS"],            "Quiz",        10,  8),
    (student_ids["Sudeep"], "Maths",           subj_map["Maths"],           "IA1",        30, 18),
    (student_ids["Sudeep"], "Maths",           subj_map["Maths"],           "IA2",        30, 21),
    (student_ids["Sudeep"], "Maths",           subj_map["Maths"],           "Assignment",  10,  7),
    (student_ids["Sudeep"], "Maths",           subj_map["Maths"],           "Quiz",        10,  6),
    (student_ids["Sudeep"], "Physics",         subj_map["Physics"],         "IA1",        30, 28),
    (student_ids["Sudeep"], "Physics",         subj_map["Physics"],         "IA2",        30, 27),
    (student_ids["Sudeep"], "Physics",         subj_map["Physics"],         "Assignment",  10, 10),
    (student_ids["Sudeep"], "Physics",         subj_map["Physics"],         "Quiz",        10,  9),
    (student_ids["Sudeep"], "Data Structures", subj_map["Data Structures"], "IA1",        30, 22),
    (student_ids["Sudeep"], "Data Structures", subj_map["Data Structures"], "IA2",        30, 25),
    (student_ids["Sudeep"], "Data Structures", subj_map["Data Structures"], "Assignment",  10,  8),
    (student_ids["Sudeep"], "Data Structures", subj_map["Data Structures"], "Quiz",        10,  7),
    # Lalith
    (student_ids["Lalith"], "DBMS",            subj_map["DBMS"],            "IA1",        30, 20),
    (student_ids["Lalith"], "DBMS",            subj_map["DBMS"],            "IA2",        30, 22),
    (student_ids["Lalith"], "DBMS",            subj_map["DBMS"],            "Assignment",  10,  8),
    (student_ids["Lalith"], "DBMS",            subj_map["DBMS"],            "Quiz",        10,  7),
    (student_ids["Lalith"], "Maths",           subj_map["Maths"],           "IA1",        30, 27),
    (student_ids["Lalith"], "Maths",           subj_map["Maths"],           "IA2",        30, 26),
    (student_ids["Lalith"], "Maths",           subj_map["Maths"],           "Assignment",  10,  9),
    (student_ids["Lalith"], "Maths",           subj_map["Maths"],           "Quiz",        10,  8),
    (student_ids["Lalith"], "Physics",         subj_map["Physics"],         "IA1",        30, 15),
    (student_ids["Lalith"], "Physics",         subj_map["Physics"],         "IA2",        30, 17),
    (student_ids["Lalith"], "Physics",         subj_map["Physics"],         "Assignment",  10,  6),
    (student_ids["Lalith"], "Physics",         subj_map["Physics"],         "Quiz",        10,  5),
    (student_ids["Lalith"], "Data Structures", subj_map["Data Structures"], "IA1",        30, 29),
    (student_ids["Lalith"], "Data Structures", subj_map["Data Structures"], "IA2",        30, 28),
    (student_ids["Lalith"], "Data Structures", subj_map["Data Structures"], "Assignment",  10, 10),
    (student_ids["Lalith"], "Data Structures", subj_map["Data Structures"], "Quiz",        10,  9),
    # Hankith
    (student_ids["Hankith"], "DBMS",            subj_map["DBMS"],            "IA1",        30, 30),
    (student_ids["Hankith"], "DBMS",            subj_map["DBMS"],            "IA2",        30, 29),
    (student_ids["Hankith"], "DBMS",            subj_map["DBMS"],            "Assignment",  10, 10),
    (student_ids["Hankith"], "DBMS",            subj_map["DBMS"],            "Quiz",        10, 10),
    (student_ids["Hankith"], "Maths",           subj_map["Maths"],           "IA1",        30, 21),
    (student_ids["Hankith"], "Maths",           subj_map["Maths"],           "IA2",        30, 19),
    (student_ids["Hankith"], "Maths",           subj_map["Maths"],           "Assignment",  10,  7),
    (student_ids["Hankith"], "Maths",           subj_map["Maths"],           "Quiz",        10,  6),
    (student_ids["Hankith"], "Physics",         subj_map["Physics"],         "IA1",        30, 19),
    (student_ids["Hankith"], "Physics",         subj_map["Physics"],         "IA2",        30, 22),
    (student_ids["Hankith"], "Physics",         subj_map["Physics"],         "Assignment",  10,  8),
    (student_ids["Hankith"], "Physics",         subj_map["Physics"],         "Quiz",        10,  7),
    (student_ids["Hankith"], "Data Structures", subj_map["Data Structures"], "IA1",        30, 25),
    (student_ids["Hankith"], "Data Structures", subj_map["Data Structures"], "IA2",        30, 24),
    (student_ids["Hankith"], "Data Structures", subj_map["Data Structures"], "Assignment",  10,  9),
    (student_ids["Hankith"], "Data Structures", subj_map["Data Structures"], "Quiz",        10,  8),
    # Harish
    (student_ids["Harish"], "Networks",    subj_map["Networks"],    "IA1",        30, 28),
    (student_ids["Harish"], "Networks",    subj_map["Networks"],    "IA2",        30, 26),
    (student_ids["Harish"], "Networks",    subj_map["Networks"],    "Assignment",  10,  9),
    (student_ids["Harish"], "Networks",    subj_map["Networks"],    "Quiz",        10,  8),
    (student_ids["Harish"], "Electronics", subj_map["Electronics"], "IA1",        30, 17),
    (student_ids["Harish"], "Electronics", subj_map["Electronics"], "IA2",        30, 20),
    (student_ids["Harish"], "Electronics", subj_map["Electronics"], "Assignment",  10,  7),
    (student_ids["Harish"], "Electronics", subj_map["Electronics"], "Quiz",        10,  6),
    (student_ids["Harish"], "Maths",       subj_map["Maths"],       "IA1",        30, 23),
    (student_ids["Harish"], "Maths",       subj_map["Maths"],       "IA2",        30, 25),
    (student_ids["Harish"], "Maths",       subj_map["Maths"],       "Assignment",  10,  8),
    (student_ids["Harish"], "Maths",       subj_map["Maths"],       "Quiz",        10,  7),
]
cursor.executemany(
    "INSERT INTO internal_marks (student_id, subject, subject_id, test_name, max_marks, obtained) VALUES (?,?,?,?,?,?)",
    marks_data
)

# NOTIFICATIONS
notifications_data = [
    ("IA2 Results Published",
     "Internal Assessment 2 results have been uploaded. Check your marks in the Marks section.",
     "exam", "All", "2026-03-12 09:00:00"),
    ("Attendance Shortage Warning",
     "Students with attendance below 75% in any subject will not be permitted to sit for end-semester exams. Please regularise your attendance immediately.",
     "urgent", "All", "2026-03-11 10:30:00"),
    ("Tech Fest Registration Open",
     "Registrations for Tech Fest 2026 are now open. Last date to register is 20th March. Visit the college portal to sign up.",
     "event", "CSE", "2026-03-10 08:00:00"),
    ("Holiday Notice — Holi",
     "The college will remain closed on 14th March 2026 on account of Holi. Classes will resume on 15th March.",
     "general", "All", "2026-03-09 14:00:00"),
    ("End Semester Exam Schedule Released",
     "The end semester examination timetable for April 2026 has been released. Check the notice board or the college portal for details.",
     "exam", "All", "2026-03-08 11:00:00"),
    ("AI Workshop — ECE Students",
     "An AI & ML workshop is scheduled on 15th March for ECE students. Attendance is mandatory. Venue: Seminar Hall, Block C.",
     "event", "ECE", "2026-03-07 09:00:00"),
    ("Library Fine Notice",
     "Students with overdue library books are requested to return them before 20th March to avoid fines.",
     "general", "All", "2026-03-06 12:00:00"),
    ("Hackathon 2026 — Team Registration",
     "Form your teams of 3-4 and register for Hackathon 2026 before 1st April. Prizes worth Rs.50,000 up for grabs!",
     "event", "CSE", "2026-03-05 15:00:00"),
]
cursor.executemany(
    "INSERT INTO notifications (title, message, type, department, created_at) VALUES (?,?,?,?,?)",
    notifications_data
)

conn.commit()
conn.close()

# VERIFY
conn2 = sqlite3.connect("database.db")
conn2.row_factory = sqlite3.Row
c = conn2.cursor()

print("=" * 55)
print("  DATABASE CREATED SUCCESSFULLY")
print("=" * 55)
print("\n USERS:")
for row in c.execute("SELECT user_id, name, role, email FROM users"):
    print(f"  [{row['user_id']}] {row['name']:<15} | {row['role']:<8} | {row['email']}")
print("\n INTERNAL MARKS (Sudeep / DBMS):")
sid = c.execute("SELECT user_id FROM users WHERE name='Sudeep'").fetchone()['user_id']
for row in c.execute("SELECT test_name, obtained, max_marks FROM internal_marks WHERE student_id=? AND subject='DBMS'", (sid,)):
    pct = round(row['obtained'] / row['max_marks'] * 100, 1)
    print(f"  {row['test_name']:<12} | {row['obtained']}/{row['max_marks']} ({pct}%)")
print("\n NOTIFICATIONS:")
for row in c.execute("SELECT title, type, department FROM notifications ORDER BY created_at DESC"):
    print(f"  [{row['type'].upper():<7}] [{row['department']:<4}] {row['title']}")
print("\n" + "=" * 55)
print("  Run: python app.py")
print("  Login: sudeep.stu@gmail.com | Password: 123")
print("=" * 55)
conn2.close()
