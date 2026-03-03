import streamlit as st
from database import get_connection
from datetime import date

def staff_dashboard(staff_user):

    st.title("👨‍🏫 Staff Attendance Panel")

    conn = get_connection()
    c = conn.cursor()

    department = st.selectbox("Select Department", ["CSE", "ECE", "MECH"])
    year = st.selectbox("Select Year", ["1", "2", "3", "4"])
    subject = st.text_input("Enter Subject Name")
    period = st.selectbox("Select Period", ["1", "2", "3", "4", "5", "6", "7", "8"])

    today = str(date.today())

    if st.button("Load Students"):

        c.execute("""
        SELECT * FROM students
        WHERE department=? AND year=?
        """, (department, year))

        students = c.fetchall()

        if students:

            st.session_state.attendance_data = []

            for student in students:
                status = st.selectbox(
                    f"{student['roll_no']} - {student['name']}",
                    ["Present", "Absent", "Late"],
                    key=student['student_id']
                )
                st.session_state.attendance_data.append(
                    (student['student_id'], subject, today, period, status)
                )

            if st.button("Submit Attendance"):
                for record in st.session_state.attendance_data:
                    c.execute("""
                    INSERT INTO attendance(student_id,subject,date,period,status)
                    VALUES (?,?,?,?,?)
                    """, record)

                conn.commit()
                st.success("Attendance Submitted Successfully ✅")

        else:
            st.warning("No students found for this class.")