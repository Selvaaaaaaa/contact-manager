import re
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
DATABASE = Path(__file__).parent / "data" / "contacts.db"


def connect():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


DATABASE.parent.mkdir(exist_ok=True)
with closing(connect()) as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    with closing(connect()) as db:
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()
            email = request.form.get("email", "").strip()

            if not name or not phone or not email:
                error = "Please fill in all three fields."
            elif len(name) > 100 or len(phone) > 50 or len(email) > 254:
                error = "One of the fields is too long."
            elif not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email):
                error = "Enter an email address like alex@example.com."
            else:
                db.execute("INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)",
                           (name, phone, email))
                db.commit()
                return redirect(url_for("index"))

        contacts = db.execute("SELECT * FROM contacts ORDER BY name COLLATE NOCASE, id").fetchall()
    return render_template("index.html", contacts=contacts, error=error), 400 if error else 200


@app.post("/delete/<int:contact_id>")
def delete(contact_id):
    with closing(connect()) as db:
        db.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
        db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()
