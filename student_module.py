import streamlit as st
from database import get_connection
import pandas as pd
import plotly.express as px
from PIL import Image
import os


def student_dashboard(user):

    st.title("🎓 Student Dashboard")

    conn = get_connection()
    c = conn.cursor()

    # ================= FETCH STUDENT =================
    c.execute("SELECT * FROM students WHERE username=?", (user["username"],))
    student = c.fetchone()

    if not student:
        st.error("Student record not found.")
        return

    student_id = student["student_id"]

    # ================= STUDENT PROFILE =================
    st.markdown("## 👤 Student Profile")

    col1, col2 = st.columns([1, 2])

    with col1:
        if student["photo_path"] and os.path.exists(student["photo_path"]):
            image = Image.open(student["photo_path"])
            st.image(image, width=200)
        else:
            st.info("No photo available")

    with col2:
        st.write(f"**Name:** {student['name']}")
        st.write(f"**Roll No:** {student['roll_no']}")
        st.write(f"**Application No:** {student['application_no']}")
        st.write(f"**Date of Birth:** {student['dob']}")
        st.write(f"**Blood Group:** {student['blood_group']}")
        st.write(f"**Parent Name:** {student['parent_name']}")
        st.write(f"**Parent Occupation:** {student['parent_occupation']}")
        st.write(f"**Parent Income:** ₹{student['parent_income']}")
        st.write(f"**Parent Contact:** {student['parent_number']}")
        st.write(f"**Course:** {student['course']}")
        st.write(f"**Course ID:** {student['course_id']}")
        st.write(f"**Department:** {student['department']}")
        st.write(f"**Year:** {student['year']}")

    st.markdown("---")

    # ================= ATTENDANCE =================
    st.markdown("## 📊 Attendance")

    c.execute("SELECT * FROM attendance WHERE student_id=?", (student_id,))
    records = c.fetchall()

    overall_percentage = 0

    if records:
        df = pd.DataFrame(records, columns=records[0].keys())

        total_classes = len(df)
        present_count = len(df[df["status"] == "Present"])
        overall_percentage = (present_count / total_classes) * 100

        # Subject-wise Attendance
        subject_group = df.groupby("subject")["status"].apply(
            lambda x: (x == "Present").sum() / len(x) * 100
        ).reset_index()

        # Trend
        df["date"] = pd.to_datetime(df["date"])
        trend_df = df.groupby("date")["status"].apply(
            lambda x: (x == "Present").sum() / len(x) * 100
        ).reset_index()

    else:
        df = None

    # ================= INTERNAL MARKS PRELOAD =================
    c.execute("SELECT * FROM internal_marks WHERE student_id=?", (student_id,))
    marks = c.fetchall()

    avg = 0

    if marks:
        marks_df = pd.DataFrame(marks, columns=marks[0].keys())
        avg = (marks_df["mark"].sum() / marks_df["max_mark"].sum()) * 100
    else:
        marks_df = None

    # ================= DASHBOARD CARDS =================
    colA, colB = st.columns(2)

    with colA:
        st.markdown(f"""
        <div class="dashboard-card">
            <h3>📊 Overall Attendance</h3>
            <h2>{overall_percentage:.2f}%</h2>
        </div>
        """, unsafe_allow_html=True)

    with colB:
        st.markdown(f"""
        <div class="dashboard-card">
            <h3>📝 Internal Performance</h3>
            <h2>{avg:.2f}%</h2>
        </div>
        """, unsafe_allow_html=True)

    # ================= ATTENDANCE DETAILS =================
    if df is not None:

        st.subheader("Subject-wise Attendance")
        st.dataframe(subject_group)

        if overall_percentage < 75:
            st.error("⚠ Warning: Attendance below 75%. Not eligible for exams.")
        else:
            st.success("✅ Attendance within safe limit.")

        fig = px.line(
            trend_df,
            x="date",
            y="status",
            markers=True,
            title="Attendance Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Daily Attendance Record")
        st.dataframe(df)

    else:
        st.info("No attendance records available.")

    st.markdown("---")

    # ================= INTERNAL MARKS DETAILS =================
    st.markdown("## 📝 Internal Marks")

    if marks_df is not None:

        st.dataframe(marks_df)

        if avg < 50:
            st.error("⚠ Academic Risk: Performance below average.")
        elif avg < 70:
            st.warning("📘 Average Performance. Try to improve.")
        else:
            st.success("🏆 Excellent Academic Performance!")

    else:
        st.info("No internal marks uploaded.")

    st.markdown("---")

    # ================= FEE STRUCTURE =================
    st.markdown("## 💰 Fee Structure")

    c.execute("SELECT * FROM fees WHERE student_id=?", (student_id,))
    fee = c.fetchone()

    if fee:
        st.write(f"**Tuition Fee:** ₹{fee['tuition_fee']}")
        st.write(f"**Exam Fee:** ₹{fee['exam_fee']}")
        st.write(f"**Other Fee:** ₹{fee['other_fee']}")
        st.write(f"**Total Fee:** ₹{fee['total_fee']}")
        st.write(f"**Paid Amount:** ₹{fee['paid_amount']}")
        st.write(f"**Due Amount:** ₹{fee['due_amount']}")
        st.write(f"**Status:** {fee['status']}")
    else:
        st.info("No fee record found.")