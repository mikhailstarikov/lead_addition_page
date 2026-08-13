from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory
import sqlite3

app = Flask(__name__)
DB_FILE = "leads.db"

VALID_SOURCES = {"Холодный", "Тёплый"}
VALID_OWNERS = {"Лидоруб", "МОП"}
VALID_STAGES = {"Новый лид", "Квалифицирован", "Назначена консультация", "Отказ"}


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""CREATE TABLE IF NOT EXISTS leads (
        id TEXT PRIMARY KEY,
        created_at TEXT,
        name TEXT,
        phone TEXT,
        source TEXT,
        owner TEXT,
        stage TEXT,
        tz_requested INTEGER
    )""")
    conn.commit()
    conn.close()


@app.route("/api/leads", methods=["GET"])
def get_leads():
    conn = get_db()
    rows = conn.execute("SELECT * FROM leads ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify(
        [
            {
                "id": r["id"],
                "name": r["name"],
                "phone": r["phone"],
                "source": r["source"],
                "owner": r["owner"],
                "stage": r["stage"],
                "tzRequested": bool(r["tz_requested"]),
                "createdAt": r["created_at"],
            }
            for r in rows
        ]
    )


@app.route("/api/leads", methods=["POST"])
def create_lead():
    data = request.json or {}

    if not data.get("name") or not data.get("phone"):
        return jsonify({"errors": ["Заполните имя и телефон"]}), 400

    if data.get("source") not in VALID_SOURCES:
        return jsonify({"errors": ["Некорректный источник"]}), 400
    if data.get("owner") not in VALID_OWNERS:
        return jsonify({"errors": ["Некорректный ответственный"]}), 400
    if data.get("stage") not in VALID_STAGES:
        return jsonify({"errors": ["Некорректный этап"]}), 400

    phone = data["phone"].strip()

    conn = get_db()
    existing = conn.execute("SELECT id FROM leads WHERE phone = ?", (phone,)).fetchone()
    conn.close()

    if existing:
        return jsonify({"errors": ["Лид с таким телефоном уже существует"]}), 409

    lead_id = f"lead_{datetime.now().timestamp()}"
    now = datetime.now().isoformat()

    conn = get_db()
    conn.execute(
        "INSERT INTO leads VALUES (?,?,?,?,?,?,?,?)",
        (
            lead_id,
            now,
            data["name"].strip(),
            phone,
            data.get("source", "Холодный"),
            data.get("owner", "Лидоруб"),
            data.get("stage", "Новый лид"),
            1 if data.get("tzRequested") else 0,
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/leads/<lead_id>/stage", methods=["PATCH"])
def update_stage(lead_id):
    data = request.json or {}
    new_stage = data.get("stage")

    if new_stage not in VALID_STAGES:
        return jsonify({"error": "Некорректный этап"}), 400

    conn = get_db()
    cur = conn.execute("UPDATE leads SET stage=? WHERE id=?", (new_stage, lead_id))
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        return jsonify({"error": "Лид не найден"}), 404
    return jsonify({"ok": True})


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(".", path)


if __name__ == "__main__":
    init_db()
    print("Запущено: http://localhost:5000")
    app.run(port=5000, debug=False)
