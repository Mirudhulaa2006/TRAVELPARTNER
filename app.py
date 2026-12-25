from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "wandermate.db"
app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

DEFAULT_PACKING = [
    "Passport / ID", "Wallet & cards", "Phone & charger", "Power bank",
    "Travel documents", "Comfortable shoes", "Toiletries", "Medications",
    "Weather-appropriate clothes", "Sunglasses", "Reusable water bottle", "Headphones"
]

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS trip (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            destination TEXT NOT NULL DEFAULT '',
            start_date TEXT NOT NULL DEFAULT '',
            end_date TEXT NOT NULL DEFAULT '',
            travellers TEXT NOT NULL DEFAULT '2',
            style TEXT NOT NULL DEFAULT 'Balanced',
            budget REAL NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS itinerary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0)
        );
        CREATE TABLE IF NOT EXISTS packing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        );
        """)
        db.execute("INSERT OR IGNORE INTO trip (id) VALUES (1)")
        count = db.execute("SELECT COUNT(*) FROM packing").fetchone()[0]
        if count == 0:
            db.executemany("INSERT INTO packing (name) VALUES (?)", [(x,) for x in DEFAULT_PACKING])

def get_state():
    with connect() as db:
        trip = dict(db.execute("SELECT * FROM trip WHERE id=1").fetchone())
        trip.pop("id", None)
        days = [dict(r) for r in db.execute("SELECT * FROM itinerary ORDER BY id")]
        expenses = [dict(r) for r in db.execute("SELECT * FROM expenses ORDER BY id DESC")]
        packing = [dict(r) for r in db.execute("SELECT * FROM packing ORDER BY id")]
        for item in packing:
            item["done"] = bool(item["done"])
        return {"trip": trip, "days": days, "expenses": expenses, "packing": packing}

@app.get("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "application": "WanderMate API"})

@app.get("/api/state")
def state():
    return jsonify(get_state())

@app.put("/api/trip")
def update_trip():
    data = request.get_json(silent=True) or {}
    destination = str(data.get("destination", "")).strip()
    start_date = str(data.get("start_date", "")).strip()
    end_date = str(data.get("end_date", "")).strip()
    travellers = str(data.get("travellers", "2"))
    style = str(data.get("style", "Balanced"))
    try:
        budget = float(data.get("budget", 0))
        if budget < 0: raise ValueError()
    except (TypeError, ValueError):
        return jsonify({"error": "Budget must be a non-negative number"}), 400
    if start_date and end_date and end_date < start_date:
        return jsonify({"error": "End date cannot be before start date"}), 400
    with connect() as db:
        db.execute("""UPDATE trip SET destination=?, start_date=?, end_date=?,
                   travellers=?, style=?, budget=? WHERE id=1""",
                   (destination, start_date, end_date, travellers, style, budget))
    return jsonify(get_state()["trip"])

@app.post("/api/itinerary")
def add_day():
    with connect() as db:
        cur = db.execute("INSERT INTO itinerary (text) VALUES (?)", ("",))
        day_id = cur.lastrowid
    return jsonify({"id": day_id, "text": ""}), 201

@app.patch("/api/itinerary/<int:item_id>")
def edit_day(item_id):
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", ""))
    with connect() as db:
        cur = db.execute("UPDATE itinerary SET text=? WHERE id=?", (text, item_id))
        if cur.rowcount == 0: return jsonify({"error": "Itinerary day not found"}), 404
    return jsonify({"id": item_id, "text": text})

@app.delete("/api/itinerary/<int:item_id>")
def delete_day(item_id):
    with connect() as db:
        cur = db.execute("DELETE FROM itinerary WHERE id=?", (item_id,))
        if cur.rowcount == 0: return jsonify({"error": "Itinerary day not found"}), 404
    return "", 204

@app.post("/api/expenses")
def add_expense():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    try: amount = float(data.get("amount", 0))
    except (TypeError, ValueError): amount = 0
    if not name or amount <= 0:
        return jsonify({"error": "Enter an expense name and an amount greater than zero"}), 400
    with connect() as db:
        cur = db.execute("INSERT INTO expenses (name, amount) VALUES (?, ?)", (name, amount))
        expense_id = cur.lastrowid
    return jsonify({"id": expense_id, "name": name, "amount": amount}), 201

@app.delete("/api/expenses/<int:item_id>")
def delete_expense(item_id):
    with connect() as db:
        cur = db.execute("DELETE FROM expenses WHERE id=?", (item_id,))
        if cur.rowcount == 0: return jsonify({"error": "Expense not found"}), 404
    return "", 204

@app.post("/api/packing")
def add_packing():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    if not name: return jsonify({"error": "Packing item name is required"}), 400
    with connect() as db:
        cur = db.execute("INSERT INTO packing (name) VALUES (?)", (name,))
        item_id = cur.lastrowid
    return jsonify({"id": item_id, "name": name, "done": False}), 201

@app.patch("/api/packing/<int:item_id>")
def update_packing(item_id):
    data = request.get_json(silent=True) or {}
    done = 1 if data.get("done") else 0
    with connect() as db:
        cur = db.execute("UPDATE packing SET done=? WHERE id=?", (done, item_id))
        if cur.rowcount == 0: return jsonify({"error": "Packing item not found"}), 404
    return jsonify({"id": item_id, "done": bool(done)})

@app.post("/api/packing/reset")
def reset_packing():
    with connect() as db:
        db.execute("DELETE FROM packing")
        db.executemany("INSERT INTO packing (name) VALUES (?)", [(x,) for x in DEFAULT_PACKING])
    return jsonify({"message": "Packing list reset"})

@app.post("/api/reset")
def reset_trip():
    with connect() as db:
        db.execute("UPDATE trip SET destination='', start_date='', end_date='', travellers='2', style='Balanced', budget=0 WHERE id=1")
        db.execute("DELETE FROM itinerary")
        db.execute("DELETE FROM expenses")
    return jsonify(get_state())

@app.errorhandler(404)
def not_found(_):
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found"}), 404
    return "Page not found", 404

if __name__ == "__main__":
    init_db()
    print("WanderMate running at http://127.0.0.1:5000")
    app.run(debug=True, host="127.0.0.1", port=5000)
