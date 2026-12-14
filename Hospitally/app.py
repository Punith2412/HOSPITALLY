import os
import sqlite3
from flask import Flask, render_template, request, redirect, jsonify
from flask_jwt_extended import JWTManager, create_access_token
import psycopg2

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "super-secret-key")
jwt = JWTManager(app)


class _SQLiteCursor:
    def __init__(self, cur):
        self._cur = cur

    def execute(self, query, params=None):
        q = query.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT").replace("%s", "?")
        return self._cur.execute(q) if params is None else self._cur.execute(q, params)

    def fetchall(self):
        return self._cur.fetchall()

    def fetchone(self):
        return self._cur.fetchone()

    def close(self):
        self._cur.close()


class _SQLiteConn:
    def __init__(self, path):
        self._conn = sqlite3.connect(path)

    def cursor(self):
        return _SQLiteCursor(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()


def _sqlite_conn():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hospitally.db")
    return _SQLiteConn(db_path)


def get_conn():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        return _sqlite_conn()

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


try:
    init_db()
except Exception as e:
    print("init_db warning:", e)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/blood")
def blood():
    return render_template("blood.html")


@app.route("/doner.html")
def doner_page():
    return render_template("doner.html")


@app.route("/request_blood", methods=["GET", "POST"])
def request_blood():
    if request.method == "GET":
        return render_template("request_blood.html")

    hospital_name = request.form.get("hospital_name")
    contact_person = request.form.get("contact_person")
    contact = request.form.get("contact_number") or request.form.get("contact")
    email = request.form.get("email")
    blood_group = request.form.get("blood_group")
    units = request.form.get("units")
    required_date = request.form.get("required_date")
    purpose = request.form.get("purpose")

    init_db()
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


@app.route("/doner", methods=["POST"])
def doner():
    name = request.form.get("name")
    age = request.form.get("age")
    gender = request.form.get("gender")
    blood_group = request.form.get("blood_group")
    phone = request.form.get("phone")
    email = request.form.get("email")
    city = request.form.get("city")
    last_donation = request.form.get("last_donation")

    init_db()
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


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if username == "admin" and password == "admin123":
        token = create_access_token(identity=username)
        return jsonify(access_token=token), 200
    return jsonify(msg="Invalid credentials"), 401


@app.route("/health")
def health():
    return jsonify(status="ok"), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
