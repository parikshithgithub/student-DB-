from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash


import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"   # required for session

DB_PATH = "database/students.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM admin WHERE username=?", (username,))
        admin = cur.fetchone()
        conn.close()

        if admin and check_password_hash(admin["password"], password):
            session["admin"] = True
            return redirect("/")
        else:
            return "Invalid username or password"

    return render_template("login.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return "All fields are required"

        hashed_password = generate_password_hash(password)

        conn = get_db()
        cur = conn.cursor()

        # check if user already exists
        cur.execute("SELECT * FROM admin WHERE username=?", (username,))
        existing_user = cur.fetchone()

        if existing_user:
            conn.close()
            return "Username already exists"

        cur.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")


# ---------- HOME ----------
@app.route("/")
def home():
    if not session.get("admin"):
        return redirect("/login")
    return render_template("home.html")



# ---------- VIEW ----------
@app.route("/view", methods=["GET"])
def view():
    if not session.get("admin"):
        return redirect("/login")

    search = request.args.get("search")
    course = request.args.get("course")

    conn = get_db()
    cur = conn.cursor()

    query = "SELECT * FROM students WHERE 1=1"
    params = []

    if search:
        query += " AND name LIKE ?"
        params.append(f"%{search}%")

    if course:
        query += " AND course = ?"
        params.append(course)

    cur.execute(query, params)
    students = cur.fetchall()
    conn.close()

    return render_template("view.html", students=students)



# ---------- ADD ----------
@app.route("/add", methods=["GET", "POST"])
def add():
    if not session.get("admin"):
        return redirect("/login")

    if request.method == "POST":
        name = request.form.get("name")
        roll = request.form.get("roll")
        email = request.form.get("email")
        course = request.form.get("course")

        conn = get_db()
        conn.execute(
            "INSERT INTO students (name, roll, email, course) VALUES (?, ?, ?, ?)",
            (name, roll, email, course)
        )
        conn.commit()
        conn.close()

        return redirect("/view")

    return render_template("add.html")


# ---------- DELETE ----------
@app.route("/delete/<int:id>")
def delete(id):
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/view")


# ---------- EDIT ----------
@app.route("/edit/<int:id>")
def edit(id):
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db()
    student = conn.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()
    conn.close()
    return render_template("edit.html", student=student)


# ---------- UPDATE ----------
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    if not session.get("admin"):
        return redirect("/login")

    name = request.form.get("name")
    roll = request.form.get("roll")
    email = request.form.get("email")
    course = request.form.get("course")

    conn = get_db()
    conn.execute("""
        UPDATE students
        SET name=?, roll=?, email=?, course=?
        WHERE id=?
    """, (name, roll, email, course, id))
    conn.commit()
    conn.close()

    return redirect("/")




if __name__ == "__main__":
    app.run(debug=True)




