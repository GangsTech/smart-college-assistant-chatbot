import streamlit as st
from database import init_db, get_connection
from auth import login_user, hash_password
from staff_module import staff_dashboard
from student_module import student_dashboard
from chatbot_engine import process_query
import os
from PIL import Image
import time
import pyttsx3
import speech_recognition as sr
import tempfile
from ai_chatbot import chat_with_ai

def load_css():
    with open("styles/style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


st.markdown('<div class="wave"></div>', unsafe_allow_html=True)

# ---------------- INITIAL SETUP ----------------
init_db()
from database import insert_dummy_data
insert_dummy_data()
st.set_page_config(page_title="Smart Attendance System", layout="wide")
load_css()

# session state defaults
if "user" not in st.session_state:
    st.session_state.user = None
if "selected_role" not in st.session_state:
    st.session_state.selected_role = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "chat_open" not in st.session_state:
    st.session_state.chat_open = False
if "typing" not in st.session_state:
    st.session_state.typing = False
if "pending_message" not in st.session_state:
    st.session_state.pending_message = None

# ---------------- GLOBAL STYLING ----------------
st.markdown("""
<style>
body { background-color: #f5f9ff; }
.stButton>button { background-color: #0056d2; color: white; }

/* Chat container */
.chat-container {
    position: fixed;
    bottom: 90px;
    right: 20px;
    width: 350px;
    height: 450px;
    background: white;
    border-radius: 15px;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.2);
    padding: 15px;
    overflow-y: auto;
    z-index: 9999;
}

.chat-header {
    font-weight: bold;
    text-align:center;
    color:#0056d2;
    margin-bottom:10px;
}

.user-msg { text-align:right; color:#0056d2; margin-bottom:8px; }
.bot-msg { text-align:left; margin-bottom:8px; }
.typing { font-style: italic; color: gray; }

/* Bubbles used inside chat-box */
.user-bubble {
    background: #2563eb;
    color: white;
    padding: 8px 12px;
    border-radius: 18px;
    margin: 6px 0;
    text-align: right;
    max-width: 85%;
    margin-left: auto;
}
.bot-bubble {
    background: #f1f5f9;
    padding: 8px 12px;
    border-radius: 18px;
    margin: 6px 0;
    text-align: left;
    max-width: 85%;
}

/* Floating chat toggle button */
.chat-toggle-btn {
    position: fixed;
    bottom: 25px;
    right: 25px;
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background-color: #0056d2;
    color: white;
    font-size: 28px;
    text-align: center;
    line-height: 60px;
    cursor: pointer;
    z-index: 9999;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
}

/* Remove Streamlit default margins */
.block-container {
    padding-bottom: 100px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TEXT TO SPEECH ----------------

# ---------------- TEXT TO SPEECH ----------------
def speak_text(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except:
        pass

# ---------------- FLOATING CHATBOT ----------------
def floating_chatbot():

    # Floating toggle button
    st.markdown("""
    <style>
    .chat-toggle-btn {
        position: fixed;
        bottom: 25px;
        right: 25px;
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background-color: #0056d2;
        color: white;
        font-size: 28px;
        text-align: center;
        line-height: 60px;
        cursor: pointer;
        z-index: 9999;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
    }

    .chat-box {
        position: fixed;
        bottom: 100px;
        right: 25px;
        width: 320px;
        height: 420px;
        background: white;
        border-radius: 15px;
        box-shadow: 0px 6px 18px rgba(0,0,0,0.25);
        padding: 12px;
        overflow-y: auto;
        z-index: 9999;
    }

    .chat-header {
        font-weight: bold;
        color: #0056d2;
        text-align: center;
        margin-bottom: 10px;
    }

    .user-bubble {
        background-color: #0056d2;
        color: white;
        padding: 8px 12px;
        border-radius: 15px;
        margin: 5px 0;
        text-align: right;
    }

    .bot-bubble {
        background-color: #f1f1f1;
        padding: 8px 12px;
        border-radius: 15px;
        margin: 5px 0;
        text-align: left;
    }
    </style>
    """, unsafe_allow_html=True)

    # Toggle state
    if "chat_open" not in st.session_state:
        st.session_state.chat_open = False

    if st.button("💬", key="chat_toggle"):
        st.session_state.chat_open = not st.session_state.chat_open

    if not st.session_state.chat_open:
        return

    # Chat window
    st.markdown('<div class="chat-box">', unsafe_allow_html=True)
    st.markdown('<div class="chat-header">🤖 AI Assistant</div>', unsafe_allow_html=True)

    # Display messages
    for sender, msg in st.session_state.chat_history:
        if sender == "You":
            st.markdown(f'<div class="user-bubble">{msg}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bot-bubble">{msg}</div>', unsafe_allow_html=True)

    # Input
    user_input = st.text_input("Type message...", key="chat_input")

    if st.button("Send", key="chat_send"):
        if user_input and st.session_state.user:
            if "ai_messages" not in st.session_state:
                st.session_state.ai_messages = [
                    {
                        "role": "system",
                        "content": f"""
You are an intelligent AI academic assistant inside a Smart Attendance System.
Current User:
Role: {st.session_state.user['role']}
Username: {st.session_state.user['username']}

Help professionally and clearly.
"""
                    }
                ]

            # Add user message
            st.session_state.ai_messages.append({"role": "user", "content": user_input})

            # Get AI response
            response = process_query(st.session_state.user, user_input)

            # Add assistant message
            st.session_state.ai_messages.append({"role": "assistant", "content": response})

            # Add to chat UI history
            st.session_state.chat_history.append(("You", user_input))
            st.session_state.chat_history.append(("Bot", response))

            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- LANDING PAGE ----------------
def landing_page():

    st.markdown('<div class="main-landing">', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])

    # ===== LEFT SIDE LOGIN PANEL =====
    with col1:
        st.markdown("""
        <div class="login-panel">
            <h2>Access Portal</h2>
        </div>
        """, unsafe_allow_html=True)

        if st.button("👨‍💼 Admin Login"):
            st.session_state.selected_role = "admin"

        if st.button("👨‍🏫 Staff Login"):
            st.session_state.selected_role = "staff"

        if st.button("👩‍🎓 Student Login"):
            st.session_state.selected_role = "student"

    # ===== RIGHT SIDE HERO =====
    with col2:
        st.markdown("""
        <div class="hero-section">
            <h1>🎓 Smart College Assistant</h1>
            <p class="subtitle">Modern Academic Management Platform powered by AI</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- LOGIN PAGE ----------------
def login_page(role):
    st.title(f"{role.upper()} LOGIN")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(username, password)

        if user and user["role"] == role:
            st.session_state.user = user
            st.session_state.selected_role = None
            st.rerun()
        else:
            st.error("Invalid credentials or wrong role")

# ---------------- ADMIN DASHBOARD ----------------

def admin_dashboard():

    st.sidebar.title("ADMIN PANEL")

    option = st.sidebar.radio(
        "Select Option",
        ["Create Student", "Create Staff", "Upload Fee Structure"]
    )

    conn = get_connection()
    c = conn.cursor()
    st.markdown("""
<div style="
background: linear-gradient(90deg,#2563eb,#1e3a8a);
padding:20px;
border-radius:15px;
color:white;
margin-bottom:20px;
">
<h2>🎓 Smart College Management System</h2>
<p>Modern Academic Intelligence Platform</p>
</div>
""", unsafe_allow_html=True)



    # ---------------- COLLEGE ANALYTICS ----------------
    st.markdown("---")
    st.title("📊 Department Analytics")

    import pandas as pd
    import plotly.express as px

    c.execute("SELECT department, COUNT(*) as count FROM students GROUP BY department")
    data = c.fetchall()

    if data:
        df = pd.DataFrame(data, columns=["department","count"])
        fig = px.bar(
            df,
            x="department",
            y="count",
            title="Department-wise Student Distribution",
            color="department"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No student data available.")

    # ---------------- ATTENDANCE DEFAULTERS ----------------
    st.markdown("---")
    st.title("⚠ Attendance Defaulters")

    c.execute("""
SELECT student_id,
SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END)*100.0/COUNT(*) as percentage
FROM attendance
GROUP BY student_id
HAVING percentage < 75
""")

    defaulters = c.fetchall()

    if defaulters:
        for d in defaulters:
            st.write(f"Student ID: {d['student_id']} - {round(d['percentage'],2)}%")
    else:
        st.success("No defaulters 🎉")



    # ================= CREATE STUDENT =================
    if option == "Create Student":

        st.title("➕ Create Student")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        student_id = st.text_input("Student ID")
        roll_no = st.text_input("Roll No")
        application_no = st.text_input("Application No")
        name = st.text_input("Student Name")
        dob = st.date_input("Date of Birth")
        blood_group = st.text_input("Blood Group")
        parent_name = st.text_input("Parent Name")
        parent_occupation = st.text_input("Parent Occupation")
        parent_income = st.number_input("Parent Income", min_value=0.0)
        parent_number = st.text_input("Parent Phone Number")
        course = st.text_input("Course")
        course_id = st.text_input("Course ID")
        department = st.selectbox("Department", ["CSE","ECE","MECH"])
        year = st.selectbox("Year", ["1","2","3","4"])

        camera_image = st.camera_input("Take Student Photo")
        photo_path = None

        if camera_image is not None:
            img = Image.open(camera_image)
            if not os.path.exists("student_photos"):
                os.makedirs("student_photos")
            photo_path = f"student_photos/{student_id}.jpg"
            img.save(photo_path)

        if st.button("Create Student"):
            try:
                c.execute(
                    "INSERT INTO users(username,password,role) VALUES (?,?,?)",
                    (username, hash_password(password), "student")
                )

                c.execute("""
                    INSERT INTO students(
                        student_id, username, roll_no, application_no,
                        name, dob, blood_group,
                        parent_name, parent_occupation, parent_income,
                        parent_number, course, course_id,
                        department, year, photo_path
                    )
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (
                    student_id, username, roll_no, application_no,
                    name, str(dob), blood_group,
                    parent_name, parent_occupation, parent_income,
                    parent_number, course, course_id,
                    department, year, photo_path
                ))

                conn.commit()
                st.success("Student Created Successfully 🎉")

            except Exception as e:
                st.error(f"Error: {e}")

    # ================= CREATE STAFF =================
    elif option == "Create Staff":

        st.title("➕ Create Staff")

        username = st.text_input("Staff Username")
        password = st.text_input("Password", type="password")
        staff_id = st.text_input("Staff ID")
        name = st.text_input("Name")
        department = st.selectbox("Department", ["CSE","ECE","MECH"])
        subject = st.text_input("Subject")

        if st.button("Create Staff"):
            try:
                c.execute(
                    "INSERT INTO users(username,password,role) VALUES (?,?,?)",
                    (username, hash_password(password), "staff")
                )

                c.execute("""
                    INSERT INTO staff(staff_id,username,name,department,subject)
                    VALUES (?,?,?,?,?)
                """, (staff_id, username, name, department, subject))

                conn.commit()
                st.success("Staff Created Successfully ✅")

            except Exception as e:
                st.error(f"Error: {e}")

    # ================= UPLOAD FEE =================
    elif option == "Upload Fee Structure":

        st.title("💰 Upload Fee Structure")

        student_id = st.text_input("Student ID")
        tuition = st.number_input("Tuition Fee", min_value=0.0)
        exam = st.number_input("Exam Fee", min_value=0.0)
        other = st.number_input("Other Fee", min_value=0.0)
        paid = st.number_input("Paid Amount", min_value=0.0)

        total = tuition + exam + other
        due = total - paid
        status = "Paid" if due <= 0 else "Pending"

        if st.button("Save Fee"):
            try:
                c.execute("""
                    INSERT INTO fees(student_id,tuition_fee,exam_fee,other_fee,
                                     total_fee,paid_amount,due_amount,status)
                    VALUES (?,?,?,?,?,?,?,?)
                """, (student_id, tuition, exam, other,
                      total, paid, due, status))

                conn.commit()
                st.success("Fee Uploaded Successfully ✅")

            except Exception as e:
                st.error(f"Error: {e}")




# ---------------- DASHBOARD ROUTER ----------------
def dashboard():

    user = st.session_state.user

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.chat_history = []
        st.rerun()

    if user["role"] == "admin":
        admin_dashboard()
    elif user["role"] == "staff":
        staff_dashboard(user)
    elif user["role"] == "student":
        student_dashboard(user)

    floating_chatbot()

# ---------------- MAIN ROUTING ----------------
if st.session_state.user is None:
    if st.session_state.selected_role is None:
        landing_page()
    else:
        login_page(st.session_state.selected_role)
else:
    dashboard()