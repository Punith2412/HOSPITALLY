import os
from flask import Flask, render_template, request, redirect, jsonify
from flask_jwt_extended import JWTManager, create_access_token
import psycopg2

app = Flask(__name__)

app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "super-secret-key")
jwt = JWTManager(app)


def get_conn():
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)
        return psycopg2.connect(database_url)
    return psycopg2.connect(
        host="localhost",
        database="hemotrix",
        user="postgres",
        password="pass",
    )


def init_db():
    try:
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
    except Exception as e:
        print("init_db warning:", e)


init_db()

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
        hospital_name = request.form["hospital_name"]
        contact_person = request.form["contact_person"]
        contact = request.form["contact_number"]
        email = request.form["email"]
        blood_group = request.form["blood_group"]
        units = request.form["units"]
        required_date = request.form["required_date"]
        purpose = request.form["purpose"]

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

    return render_template("request_blood.html")


@app.route("/doner", methods=["POST", "GET"])
def doner():
    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        blood_group = request.form["blood_group"]
        phone = request.form["phone"]
        email = request.form["email"]
        city = request.form["city"]
        last_donation = request.form["last_donation"]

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
