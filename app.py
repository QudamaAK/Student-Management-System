from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

DATABASE = os.path.join(os.path.dirname(__file__), "students.db")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        """)
@app.route("/health")
def health():
    return {"status": "healthy"}, 200

@app.route("/")
def index():
    with get_db_connection() as conn:
        students = conn.execute(
            "SELECT * FROM students ORDER BY id"
        ).fetchall()

    return render_template("index.html", students=students)


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not email or not course:
        return "All fields are required.", 400

    try:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
                (name, email, course)
            )
    except sqlite3.IntegrityError:
        return "Email already exists.", 400

    return redirect(url_for("index"))


@app.route("/update/<int:student_id>", methods=["POST"])
def update_student(student_id):
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not email or not course:
        return "All fields are required.", 400

    try:
        with get_db_connection() as conn:
            result = conn.execute(
                "UPDATE students SET name=?, email=?, course=? WHERE id=?",
                (name, email, course, student_id)
            )

            if result.rowcount == 0:
                return "Student not found.", 404

    except sqlite3.IntegrityError:
        return "Email already exists.", 400

    return redirect(url_for("index"))


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db_connection() as conn:
        result = conn.execute(
            "DELETE FROM students WHERE id=?",
            (student_id,)
        )

        if result.rowcount == 0:
            return "Student not found.", 404

    return redirect(url_for("index"))


initialize_database()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
