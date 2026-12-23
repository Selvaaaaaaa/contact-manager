import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)
VERSION = os.getenv("APP_VERSION", "3.0")
if VERSION not in ("2.0", "3.0"):
    raise ValueError("APP_VERSION must be 2.0 or 3.0")
GROUPS = ("Family", "Friends", "Work", "Other") if VERSION == "3.0" else ()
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
    if GROUPS:
        db.execute("BEGIN IMMEDIATE")
        columns = {row["name"] for row in db.execute("PRAGMA table_info(contacts)")}
        if "favorite" not in columns:
            db.execute("ALTER TABLE contacts ADD COLUMN favorite INTEGER NOT NULL DEFAULT 0")
        if "group_name" not in columns:
            db.execute("ALTER TABLE contacts ADD COLUMN group_name TEXT NOT NULL DEFAULT ''")
        db.commit()


@app.route("/", methods=["GET", "POST"])
@app.route("/edit/<int:contact_id>", methods=["GET", "POST"])
def index(contact_id=None):
    error = None
    with closing(connect()) as db:
        current = None
        if contact_id is not None:
            current = db.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone()
            if current is None:
                abort(404)
        if request.method == "POST":
            group = request.form.get("group_name", "")
            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()
            email = request.form.get("email", "").strip()

            if not name or not phone or not email:
                error = "Please fill in all three fields."
            elif len(name) > 100 or len(phone) > 50 or len(email) > 254:
                error = "One of the fields is too long."
            elif not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email):
                error = "Enter an email address like alex@example.com."
            elif group and group not in GROUPS:
                error = "Choose a valid group."
            else:
                if current is None:
                    contact_id = db.execute(
                        "INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)",
                        (name, phone, email)
                    ).lastrowid
                else:
                    db.execute("UPDATE contacts SET name=?, phone=?, email=? WHERE id=?",
                               (name, phone, email, contact_id))
                if GROUPS:
                    db.execute("UPDATE contacts SET group_name=? WHERE id=?", (group, contact_id))
                db.commit()
                return redirect(url_for("index"))

        order = "name COLLATE NOCASE, id"
        if GROUPS:
            order = "favorite DESC, " + order
        contacts = db.execute("SELECT * FROM contacts ORDER BY " + order).fetchall()
    return render_template("index.html", contacts=contacts, error=error, current=current,
                           values=request.form if error else dict(current or {}),
                           version=VERSION, groups=GROUPS), 400 if error else 200


@app.post("/favorite/<int:contact_id>")
def favorite(contact_id):
    if not GROUPS:
        abort(404)
    with closing(connect()) as db:
        if not db.execute("UPDATE contacts SET favorite=1-favorite WHERE id=?",
                          (contact_id,)).rowcount:
            abort(404)
        db.commit()
    return redirect(url_for("index"))


@app.post("/delete/<int:contact_id>")
def delete(contact_id):
    with closing(connect()) as db:
        db.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
        db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()
