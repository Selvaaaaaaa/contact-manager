"""Run inside a disposable v2 container with an empty database."""
import importlib
import os

import app


def client(version):
    os.environ["APP_VERSION"] = version
    importlib.reload(app)
    app.app.testing = True
    return app.app.test_client()


v2 = client("2.0")
assert b"No contacts yet" in v2.get("/").data
data = dict(name="Ana", phone="123", email="ana@example.com")
assert v2.post("/", data=data).status_code == 302
with app.closing(app.connect()) as db:
    contact_id = db.execute("SELECT id FROM contacts").fetchone()[0]
edit = f"/edit/{contact_id}"
star = f"/favorite/{contact_id}"
v3 = client("3.0")
assert b"ana@example.com" in v3.get("/").data
assert v3.post(edit, data=dict(data, group_name="Work")).status_code == 302
assert v3.post(star).status_code == 302
v2 = client("2.0")
assert v2.post(star).status_code == 404
assert v2.post(edit, data=dict(data, name="Anna")).status_code == 302
v3 = client("3.0")
assert v3.post(edit, data=dict(data, email="invalid")).status_code == 400
page = v3.get("/").data
assert b"Anna" in page and b'data-group="Work"' in page and b'data-favorite="1"' in page
print("Upgrade, downgrade, validation and persistence passed")
