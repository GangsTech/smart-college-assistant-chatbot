import streamlit as st
from database import get_connection
from datetime import date

def staff_dashboard(user):

    st.sidebar.title("STAFF PANEL")

    option = st.sidebar.radio(
        "Select Option",
        ["Mark Attendance", "Upload Internal Marks"]
    )

    conn = get_connection()
    c = conn.cursor()

    # ================= MARK ATTENDANCE =================
    if option == "Mark Attendance":

        st.title("📋 Mark Attendance")

        department = st.selectbox("Department", ["CSE", "ECE", "MECH"])
        year = st.selectbox("Year", ["1", "2", "3", "4"])
        subject = st.text_input("Subject")
        period = st.selectbox("Period", ["1","2","3","4","5","6","7","8"])

        today = str(date.today())

        if st.button("Load Students"):

            c.execute("""
                SELECT * FROM students
                WHERE department=? AND year=?
            """, (department, year))

            students = c.fetchall()

            if students:
                st.session_state.loaded_students = students
                st.session_state.attendance_meta = (subject, period, today)
            else:
                st.warning("No students found.")

        if "loaded_students" in st.session_state:

            students = st.session_state.loaded_students
            subject, period, today = st.session_state.attendance_meta

            attendance_data = []

            for student in students:
                status = st.selectbox(
                    f"{student['roll_no']} - {student['name']}",
                    ["Present","Absent","Late"],
                    key=f"{student['student_id']}_{period}"
                )
                attendance_data.append(
                    (student["student_id"], subject, today, period, status)
                )

            if st.button("Submit Attendance"):

                for record in attendance_data:
                    c.execute("""
                        INSERT INTO attendance(student_id,subject,date,period,status)
                        VALUES (?,?,?,?,?)
                    """, record)

                conn.commit()
                st.success("Attendance Submitted ✅")

                del st.session_state.loaded_students
                del st.session_state.attendance_meta


    # ================= UPLOAD INTERNAL MARKS =================
    if option == "Upload Internal Marks":

        st.title("📝 Upload Internal Marks")

        department = st.selectbox("Department", ["CSE", "ECE", "MECH"])
        year = st.selectbox("Year", ["1", "2", "3", "4"])
        subject = st.text_input("Subject Name")
        max_mark = st.number_input("Maximum Mark", min_value=1.0)

        if st.button("Load Students for Marks"):

            c.execute("""
                SELECT * FROM students
                WHERE department=? AND year=?
            """, (department, year))

            students = c.fetchall()

            if students:
                st.session_state.loaded_marks_students = students
                st.session_state.marks_meta = (subject, max_mark)
            else:
                st.warning("No students found.")

        if "loaded_marks_students" in st.session_state:

            students = st.session_state.loaded_marks_students
            subject, max_mark = st.session_state.marks_meta

            marks_data = []

            for student in students:
                mark = st.number_input(
                    f"{student['roll_no']} - {student['name']}",
                    min_value=0.0,
                    max_value=max_mark,
                    key=f"mark_{student['student_id']}"
                )

                marks_data.append(
                    (student["student_id"], subject, mark, max_mark)
                )

            if st.button("Submit Marks"):

                for record in marks_data:
                    c.execute("""
                        INSERT INTO internal_marks(student_id,subject,mark,max_mark)
                        VALUES (?,?,?,?)
                    """, record)

                conn.commit()
                st.success("Internal Marks Uploaded Successfully ✅")

                del st.session_state.loaded_marks_students
                del st.session_state.marks_meta