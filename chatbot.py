from database import get_connection

def get_chatbot_response(user_role, user_id, message):

    conn = get_connection()
    c = conn.cursor()

    message = message.lower()

    if "attendance percentage" in message and user_role == "student":
        c.execute("SELECT COUNT(*) FROM attendance WHERE student_id=?", (user_id,))
        total = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM attendance WHERE student_id=? AND status='Present'", (user_id,))
        present = c.fetchone()[0]

        if total == 0:
            return "No attendance data found."

        percent = (present / total) * 100
        return f"Your attendance percentage is {percent:.2f}%"

    if "fee" in message and user_role == "student":
        c.execute("SELECT due FROM fees WHERE student_id=?", (user_id,))
        fee = c.fetchone()
        if fee:
            return f"Your due amount is ₹{fee[0]}"
        else:
            return "No fee record found."

    return "I am your Smart College Assistant 🤖"