#AI Disclosure: With this file, app.py, its main goal acts as the backend API for the project. It deals with all the user and admin logic, for creation of accounts, API requests, and connecting the UI to
#the database amd VLLM servers. For this program, the boiler plate was created using AI, with some modifications and comments made for each section. Code was also inspired by previous projects for this class
#ALL CODE WAS REVIEWED

import os
import getpass
import click
import requests
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, request, jsonify, render_template, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

VLLM_URL = os.getenv("VLLM_URL", "http://172.31.10.205:8000")
VLLM_MODEL = os.getenv("VLLM_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "172.31.2.60"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "quiz_builder"),
        user=os.getenv("DB_USER", "quiz_user"),
        password=os.getenv("DB_PASSWORD", ""),
    )


@app.cli.command("create-admin")
def create_admin_command():
    """One-time command to create the initial admin user."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username FROM users WHERE role = 'admin' LIMIT 1")
            existing = cur.fetchone()
            if existing:
                click.echo(f"An admin user already exists ('{existing[1]}'). Exiting.")
                return

            username = input("Admin username: ").strip()
            if not username:
                click.echo("Error: Username cannot be empty.")
                return

            password = getpass.getpass("Admin password: ")
            confirm = getpass.getpass("Confirm admin password: ")
            if not password or password != confirm:
                click.echo("Error: Passwords are empty or do not match.")
                return

            pw_hash = generate_password_hash(password)
            cur.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, 'admin')",
                (username, pw_hash),
            )
    click.echo(f"Admin account '{username}' created.")


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    with get_db_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, username, role FROM users WHERE id = %s", (uid,))
            return cur.fetchone()


@app.get("/health")
@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "model": VLLM_MODEL}), 200


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"Error": "Username and password are required."}), 400

    with get_db_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT id, username, password_hash, role FROM users WHERE username = %s",
                (username,),
            )
            user = cur.fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"Error": "Invalid username or password."}), 401

    session.clear()
    session["user_id"] = user["id"]
    session["role"] = user["role"]
    return jsonify({"user": {"id": user["id"], "username": user["username"], "role": user["role"]}}), 200


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"status": "logged_out"}), 200


@app.get("/api/me")
def me():
    user = current_user()
    if not user:
        return jsonify({"authenticated": False, "user": None}), 200
    return jsonify({"authenticated": True, "user": user}), 200


@app.get("/api/users")
def list_users():
    user = current_user()
    if not user:
        return jsonify({"Error": "Authentication required. Access Denied"}), 401
    if user["role"] != "admin":
        return jsonify({"Error": "Admin privileges required. Access Denied"}), 403

    with get_db_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, username, role, created_at FROM users WHERE role = 'user' ORDER BY id ASC")
            rows = cur.fetchall()
    return jsonify({"users": rows}), 200


@app.post("/api/users")
def create_regular_user():
    user = current_user()
    if not user:
        return jsonify({"Error": "Authentication required. Access Denied"}), 401
    if user["role"] != "admin":
        return jsonify({"Error": "Only admin can create regular user accounts."}), 403

    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "Username and password are required. Access Denied"}), 400

    pw_hash = generate_password_hash(password)
    try:
        with get_db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO users (username, password_hash, role)
                    VALUES (%s, %s, 'user')
                    RETURNING id, username, role
                    """,
                    (username, pw_hash),
                )
                created = cur.fetchone()
    except psycopg2.IntegrityError:
        return jsonify({"error": "Username already exists."}), 409

    return jsonify({"user": created}), 201


@app.delete("/api/users/<int:user_id>")
def delete_regular_user(user_id):
    user = current_user()
    if not user:
        return jsonify({"Error": "Authentication required."}), 401
    if user["role"] != "admin":
        return jsonify({"Error": "Only admin can delete user accounts."}), 403

    with get_db_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("DELETE FROM users WHERE id = %s AND role = 'user' RETURNING id, username", (user_id,))
            deleted = cur.fetchone()

    if not deleted:
        return jsonify({"Error": "Regular user not found."}), 404
    return jsonify({"deleted": deleted}), 200


@app.get("/api/quizzes")
def list_quizzes():
    user = current_user()
    if not user:
        return jsonify({"error": "Authentication required."}), 401

    with get_db_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, owner_id, title, content, created_at
                FROM quizzes
                WHERE owner_id = %s
                ORDER BY id DESC
                """,
                (user["id"],),
            )
            rows = cur.fetchall()
    return jsonify({"quizzes": rows}), 200


@app.post("/api/generate-quiz")
def generate_quiz():
    user = current_user()
    if not user:
        return jsonify({"Error": "Authentication required."}), 401

    payload = request.get_json(silent=True) or {}
    lesson = (payload.get("lesson") or payload.get("topic") or "Computer Science").strip()
    prompt = (
        f"Create 2 practice questions based on this computer science topic or lesson:\n{lesson}\n\n"
        "For EACH question, provide:\n"
        "1. The question\n"
        "2. The correct answer\n"
        "3. A short supporting passage explaining why it is correct."
    )

    resp = requests.post(
        f"{VLLM_URL}/v1/chat/completions",
        json={
            "model": VLLM_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 400,
            "temperature": 0.4,
        },
        timeout=120,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]

    with get_db_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO quizzes (owner_id, title, content)
                VALUES (%s, %s, %s)
                RETURNING id, owner_id, title, content, created_at
                """,
                (user["id"], lesson[:120], content),
            )
            saved = cur.fetchone()

    return jsonify({"quiz": saved}), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
