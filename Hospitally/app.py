import os
from flask import Flask, render_template, request, redirect, jsonify
from flask_jwt_extended import JWTManager, create_access_token
import psycopg2

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "super-secret-key")
jwt = JWTManager(app)


def get_conn():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set in Render Environment")

    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    # Render Postgres requires SSL
    if "sslmode=" not in database_url:
        database_url += ("&" if "?" in database_url else "?") + "sslmode=require"

    return psycopg2.connect(database_url)


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS request_blood (
            id SERIAL PRIMARY KEY,
            hospital_name TEXT,
            contact_person TEXT,
            contact TEXT,
            email TEXT,
            blood_group TEXT,
            units TEXT,
            required_date TEXT,
            purpose TEXT
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS donor (
            id SERIAL PRIMARY KEY,
            name TEXT,
            age TEXT,
            gender TEXT,
            blood_group TEXT,
            phone TEXT,
            email TEXT,
            city TEXT,
            last_donation TEXT
        );
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("Database tables ready")


try:
    init_db()
except Exception as e:
    print("init_db failed:", e)

form = []


@app.route("/")
def index():
    return render_template("index.html", form=form)


@app.route("/blood")
def blood():
    return render_template("blood.html")


@app.route("/request_blood", methods=["POST", "GET"])
def request_blood():
    if request.method == "POST":
        try:
            hospital_name = request.form.get("hospital_name", "")
            contact_person = request.form.get("contact_person", "")
            contact = request.form.get("contact_number", "")
            email = request.form.get("email", "")
            blood_group = request.form.get("blood_group", "")
            units = request.form.get("units", "")
            required_date = request.form.get("required_date", "")
            purpose = request.form.get("purpose", "")

            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO request_blood
                (hospital_name, contact_person, contact, email, blood_group, units, required_date, purpose)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (hospital_name, contact_person, contact, email, blood_group, units, required_date, purpose))
            conn.commit()
            cur.close()
            conn.close()
            return redirect("/")
        except Exception as e:
            # Show real error so we can fix it
            return f"<h2>Database error</h2><pre>{e}</pre>", 500

    return render_template("request_blood.html")


@app.route("/doner", methods=["POST", "GET"])
def doner():
    if request.method == "POST":
        try:
            name = request.form.get("name", "")
            age = request.form.get("age", "")
            gender = request.form.get("gender", "")
            blood_group = request.form.get("blood_group", "")
            phone = request.form.get("phone", "")
            email = request.form.get("email", "")
            city = request.form.get("city", "")
            last_donation = request.form.get("last_donation", "")

            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO donor
                (name, age, gender, blood_group, phone, email, city, last_donation)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (name, age, gender, blood_group, phone, email, city, last_donation))
            conn.commit()
            cur.close()
            conn.close()
            return redirect("/")
        except Exception as e:
            return f"<h2>Database error</h2><pre>{e}</pre>", 500

    return render_template("doner.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.get_json(silent=True)
        if data:
            username = data.get("username", "").strip()
            password = data.get("password", "").strip()
        else:
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()

        if username == "admin" and password == "1234":
            access_token = create_access_token(identity=username)
            return jsonify({"access_token": access_token}), 200
        return jsonify({"message": "Invalid credentials"}), 401

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)
