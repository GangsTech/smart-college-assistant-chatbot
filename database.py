import sqlite3
import hashlib

# ---------------- CONNECTION ----------------
def get_connection():
    conn = sqlite3.connect("smart_attendance.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------------- INITIALIZE DATABASE ----------------
def init_db():
    conn = get_connection()
    c = conn.cursor()

    # ================= USERS TABLE =================
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','staff','student'))
    )
    """)

    # ================= STUDENTS TABLE (FULL BIODATA) =================
    c.execute("""
    CREATE TABLE IF NOT EXISTS students(
        student_id TEXT PRIMARY KEY,
        username TEXT UNIQUE,
        roll_no TEXT,
        application_no TEXT,
        name TEXT,
        dob TEXT,
        blood_group TEXT,
        parent_name TEXT,
        parent_occupation TEXT,
        parent_income REAL,
        parent_number TEXT,
        course TEXT,
        course_id TEXT,
        department TEXT,
        year TEXT,
        photo_path TEXT,
        FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
    )
    """)

    # ================= STAFF TABLE =================
    c.execute("""
    CREATE TABLE IF NOT EXISTS staff(
        staff_id TEXT PRIMARY KEY,
        username TEXT UNIQUE,
        name TEXT,
        department TEXT,
        subject TEXT,
        FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
    )
    """)

    # ================= ATTENDANCE TABLE =================
    c.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        subject TEXT,
        date TEXT,
        period TEXT,
        status TEXT CHECK(status IN ('Present','Absent','Late')),
        FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE CASCADE
    )
    """)

    # ================= INTERNAL MARKS TABLE =================
    c.execute("""
    CREATE TABLE IF NOT EXISTS internal_marks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        subject TEXT,
        mark REAL,
        max_mark REAL,
        FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE CASCADE
    )
    """)

    # ================= FEES TABLE =================
    c.execute("""
    CREATE TABLE IF NOT EXISTS fees(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        tuition_fee REAL,
        exam_fee REAL,
        other_fee REAL,
        total_fee REAL,
        paid_amount REAL,
        due_amount REAL,
        status TEXT CHECK(status IN ('Paid','Pending')),
        FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE CASCADE
    )
    """)

    # ================= DEFAULT ADMIN CREATION =================
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        default_password = hashlib.sha256("admin123".encode()).hexdigest()
        c.execute(
            "INSERT INTO users(username,password,role) VALUES (?,?,?)",
            ("admin", default_password, "admin")
        )
    conn.commit()
    conn.close()
def insert_dummy_data():

    conn = get_connection()
    c = conn.cursor()

    # Check if dummy already exists
    c.execute("SELECT * FROM students WHERE student_id='STU001'")
    if c.fetchone():
        conn.close()
        return

    # ---------- CREATE DUMMY STUDENT ----------
    c.execute("""
    INSERT INTO users(username,password,role)
    VALUES ('student1','dummyhash','student')
    """)

    c.execute("""
    INSERT INTO students(
        student_id, username, roll_no, application_no,
        name, dob, blood_group,
        parent_name, parent_occupation, parent_income,
        parent_number, course, course_id,
        department, year, photo_path
    )
    VALUES (
        'STU001','student1','CSE001','APP001',
        'Arun Kumar','2003-05-12','O+',
        'Ramesh Kumar','Engineer',600000,
        '9876543210','B.Tech CSE','CSE2024',
        'CSE','3',NULL
    )
    """)

    # ---------- ATTENDANCE ----------
    attendance_data = [
        ('STU001','Maths','2024-03-01','1','Present'),
        ('STU001','Maths','2024-03-02','1','Absent'),
        ('STU001','Physics','2024-03-01','2','Present'),
        ('STU001','Physics','2024-03-02','2','Present'),
        ('STU001','DSA','2024-03-03','3','Present'),
        ('STU001','DSA','2024-03-04','3','Late'),
    ]

    c.executemany("""
    INSERT INTO attendance(student_id,subject,date,period,status)
    VALUES (?,?,?,?,?)
    """, attendance_data)

    # ---------- INTERNAL MARKS ----------
    marks_data = [
        ('STU001','Maths',45,50),
        ('STU001','Physics',40,50),
        ('STU001','DSA',48,50),
        ('STU001','OS',42,50)
    ]

    c.executemany("""
    INSERT INTO internal_marks(student_id,subject,mark,max_mark)
    VALUES (?,?,?,?)
    """, marks_data)

    # ---------- FEES ----------
    c.execute("""
    INSERT INTO fees(
        student_id,tuition_fee,exam_fee,other_fee,
        total_fee,paid_amount,due_amount,status
    )
    VALUES (
        'STU001',50000,5000,2000,
        57000,40000,17000,'Pending'
    )
    """)

    conn.commit()
    conn.close()
    