from flask import Flask, render_template, request, redirect, session
from flask_bcrypt import Bcrypt
import sqlite3

app = Flask(__name__)

app.secret_key = "supersecretkey"

bcrypt = Bcrypt(app)


# CREATE DATABASE
def init_db():

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.commit()

    conn.close()


init_db()


# HOME
@app.route("/")
def home():
    return render_template("index.html")


# REGISTER
@app.route("/register", methods=["GET", "POST"])

def register():

    if request.method == "POST":

        username = request.form["username"]

        password = request.form["password"]

        # HASH PASSWORD
        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        conn = sqlite3.connect("database.db")

        cursor = conn.cursor()

        try:

            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )

            conn.commit()

            return redirect("/login")

        except:

            return "Username already exists"

        finally:

            conn.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])

def login():

    if request.method == "POST":

        username = request.form["username"]

        password = request.form["password"]

        conn = sqlite3.connect("database.db")

        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        user = cursor.fetchone()

        conn.close()

        if user and bcrypt.check_password_hash(
            user[2],
            password
        ):

            session["user"] = username

            return redirect("/dashboard")

        else:

            return "Invalid Username or Password"

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")

def dashboard():

    if "user" in session:

        return render_template(
            "dashboard.html",
            username=session["user"]
        )

    return redirect("/login")


# LOGOUT
@app.route("/logout")

def logout():

    session.pop("user", None)

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)