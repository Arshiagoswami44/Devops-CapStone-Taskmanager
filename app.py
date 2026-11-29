import sqlite3
from flask import Flask, request, jsonify, render_template_string, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "simple-devops-secret"
DB_NAME = "notes.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Simple DevOps Notes</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; background: #f4f6f9; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.1); }
        input, textarea { width: 100%; padding: 8px; margin: 6px 0; box-sizing: border-box; }
        button { background: #2563eb; color: white; border: none; padding: 10px 16px; border-radius: 5px; cursor: pointer; }
        .note { border-bottom: 1px solid #eee; padding: 10px 0; display: flex; justify-content: space-between; }
        .del { background: #dc2626; padding: 5px 10px; font-size: 12px; }
    </style>
</head>
<body>
<div class="card">
    {% if not session.get('user') %}
        <h2>Login - DevOps Notes App</h2>
        <form method="POST" action="/login">
            <input type="text" name="username" placeholder="Username (admin)" required>
            <input type="password" name="password" placeholder="Password (1234)" required>
            <button type="submit">Login</button>
        </form>
    {% else %}
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <h2>My Notes ({{ session['user'] }})</h2>
            <a href="/logout">Logout</a>
        </div>
        <form method="POST" action="/add">
            <input type="text" name="title" placeholder="Note Title" required>
            <textarea name="content" placeholder="Write something..." required></textarea>
            <button type="submit">Add Note</button>
        </form>
        <hr>
        {% for note in notes %}
            <div class="note">
                <div><strong>{{ note[1] }}</strong><br><small>{{ note[2] }}</small></div>
                <a href="/delete/{{ note[0] }}"><button class="del">Delete</button></a>
            </div>
        {% endfor %}
    {% endif %}
</div>
</body>
</html>
"""

@app.route("/")
def home():
    init_db()
    conn = sqlite3.connect(DB_NAME)
    notes = conn.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    conn.close()
    return render_template_string(HTML_PAGE, notes=notes)

@app.route("/login", methods=["POST"])
def login():
    if request.form["username"] == "admin" and request.form["password"] == "1234":
        session["user"] = "admin"
    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/add", methods=["POST"])
def add_note():
    if session.get("user"):
        conn = sqlite3.connect(DB_NAME)
        conn.execute("INSERT INTO notes (title, content) VALUES (?, ?)",
                     (request.form["title"], request.form["content"]))
        conn.commit()
        conn.close()
    return redirect(url_for("home"))

@app.route("/delete/<int:note_id>")
def delete_note(note_id):
    if session.get("user"):
        conn = sqlite3.connect(DB_NAME)
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
        conn.close()
    return redirect(url_for("home"))

@app.route("/health")
def health():
    return jsonify({"status": "UP"}), 200

@app.route("/api/notes", methods=["GET"])
def api_notes():
    init_db()
    conn = sqlite3.connect(DB_NAME)
    rows = conn.execute("SELECT id, title, content FROM notes").fetchall()
    conn.close()
    return jsonify([{"id": r[0], "title": r[1], "content": r[2]} for r in rows])

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5001, debug=True)
