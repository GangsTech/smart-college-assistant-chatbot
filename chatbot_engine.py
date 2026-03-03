import re
from database import get_connection
from datetime import date

# ---------------- INTENT DETECTION ----------------
def detect_intent(message):

    message = message.lower()

    if "attendance" in message and "percentage" in message:
        return "attendance_percentage"

    if "today" in message and "attendance" in message:
        return "today_attendance"

    if "mark" in message:
        return "marks"

    if "fee" in message or "due" in message:
        return "fee"

    if "defaulter" in message or "below 75" in message:
        return "defaulters"

    if "absent" in message:
        return "absentees"

    return "unknown"


# ---------------- ENTITY EXTRACTION ----------------
def extract_entities(message):

    message = message.lower()

    departments = ["cse", "ece", "mech"]
    years = ["1", "2", "3", "4"]

    department = None
    year = None

    for d in departments:
        if d in message:
            department = d.upper()

    for y in years:
        if f"{y} year" in message or f"{y}year" in message:
            year = y

    return department, year


# ---------------- MAIN PROCESS FUNCTION ----------------
def process_query(user, message):

    conn = get_connection()
    c = conn.cursor()

    role = user["role"]
    username = user["username"]

    intent = detect_intent(message)
    department, year = extract_entities(message)

    # ================= STUDENT =================
    if role == "student":

        c.execute("SELECT student_id FROM students WHERE username=?", (username,))
        student = c.fetchone()

        if not student:
            return "Student record not found."

        student_id = student["student_id"]

        if intent == "attendance_percentage":
            c.execute("SELECT * FROM attendance WHERE student_id=?", (student_id,))
            records = c.fetchall()

            if not records:
                return "No attendance records available."

            total = len(records)
            present = len([r for r in records if r["status"]=="Present"])
            percent = (present/total)*100

            return f"Your attendance percentage is {percent:.2f}%"

        if intent == "today_attendance":
            today = str(date.today())
            c.execute("""
                SELECT subject,period,status FROM attendance
                WHERE student_id=? AND date=?
            """, (student_id, today))
            records = c.fetchall()

            if not records:
                return "No attendance marked today."

            response = "Today's Attendance:\n"
            for r in records:
                response += f"{r['subject']} - Period {r['period']} : {r['status']}\n"

            return response

        if intent == "marks":
            c.execute("""
                SELECT subject,mark,max_mark FROM internal_marks
                WHERE student_id=?
            """, (student_id,))
            marks = c.fetchall()

            if not marks:
                return "No internal marks uploaded."

            response = "Your Internal Marks:\n"
            for m in marks:
                response += f"{m['subject']} : {m['mark']}/{m['max_mark']}\n"

            return response

        if intent == "fee":
            c.execute("""
                SELECT total_fee,paid_amount,due_amount,status
                FROM fees WHERE student_id=?
            """, (student_id,))
            fee = c.fetchone()

            if not fee:
                return "No fee record found."

            return f"Total Fee: ₹{fee['total_fee']}\nPaid: ₹{fee['paid_amount']}\nDue: ₹{fee['due_amount']}\nStatus: {fee['status']}"

        return "I can help you with attendance, marks, and fee details."


    # ================= STAFF =================
    if role == "staff":

        if intent == "absentees":

            today = str(date.today())

            query = """
                SELECT student_id,subject FROM attendance
                WHERE date=? AND status='Absent'
            """
            params = [today]

            if department:
                query += " AND student_id IN (SELECT student_id FROM students WHERE department=?)"
                params.append(department)

            if year:
                query += " AND student_id IN (SELECT student_id FROM students WHERE year=?)"
                params.append(year)

            c.execute(query, params)
            absentees = c.fetchall()

            if not absentees:
                return "No absentees found."

            response = "Absentees:\n"
            for a in absentees:
                response += f"{a['student_id']} ({a['subject']})\n"

            return response

        return "I can help with absentees and attendance queries."


    # ================= ADMIN =================
    if role == "admin":

        if intent == "defaulters":

            query = """
                SELECT student_id,
                SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END)*100.0/
                COUNT(*) as percentage
                FROM attendance
            """

            if department:
                query += " WHERE student_id IN (SELECT student_id FROM students WHERE department=?)"

            query += " GROUP BY student_id HAVING percentage < 75"

            if department:
                c.execute(query, (department,))
            else:
                c.execute(query)

            defaulters = c.fetchall()

            if not defaulters:
                return "No defaulters found."

            response = "Defaulters:\n"
            for d in defaulters:
                response += f"{d['student_id']} - {d['percentage']:.2f}%\n"

            return response

        return "I can provide analytics and defaulter information."

    return "I did not understand your request."