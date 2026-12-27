from flask import Flask, render_template, request, jsonify
import sqlite3
from dsa_engine import CampusFindEngine, ItemRecord, linear_search, bubble_sort, insertion_sort
from seed_data import generate_50_records

app = Flask(__name__)
DB_PATH = "campusfind.db"
engine = CampusFindEngine()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                item_id TEXT PRIMARY KEY, name TEXT, category TEXT,
                description TEXT, location TEXT, date TEXT,
                report_type TEXT, status TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id TEXT, claimant_name TEXT, reason TEXT, status TEXT
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        if count == 0:
            for rec in generate_50_records():
                conn.execute(
                    "INSERT INTO items VALUES (?,?,?,?,?,?,?,?)",
                    (rec.item_id, rec.name, rec.category, rec.description,
                     rec.location, rec.date, rec.report_type, rec.status)
                )
        conn.commit()

    # Load DB records into custom DSA engine (avoid duplicate loading)
    if engine.linked_list.size == 0:
        with sqlite3.connect(DB_PATH) as conn:
            rows = conn.execute("SELECT * FROM items").fetchall()
            for r in rows:
                engine.add_item(ItemRecord(*r))


init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/items", methods=["GET", "POST"])
def items():
    if request.method == "POST":
        d = request.json
        item_id = d["item_id"].strip()
        if engine.linked_list.find_by_id(item_id):
            return jsonify({"error": f"Item ID '{item_id}' already exists."}), 400
        rec = ItemRecord(
            item_id=item_id, name=d["name"].strip(), category=d["category"].strip(),
            description=d.get("description", "").strip(), location=d["location"].strip(),
            date=d["date"].strip(), report_type=d["report_type"].strip(), status="active"
        )
        engine.add_item(rec)
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO items VALUES (?,?,?,?,?,?,?,?)",
                (rec.item_id, rec.name, rec.category, rec.description,
                 rec.location, rec.date, rec.report_type, rec.status)
            )
        return jsonify({"ok": True, "item": rec.to_dict()})

    return jsonify([i.to_dict() for i in engine.linked_list.get_all()])


@app.route("/api/items/<item_id>", methods=["DELETE"])
def delete_item(item_id):
    removed = engine.delete_item(item_id)
    if not removed:
        return jsonify({"error": "Item not found"}), 404
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM items WHERE item_id=?", (item_id,))
    return jsonify({"ok": True, "deleted": removed.to_dict()})


@app.route("/api/undo", methods=["GET", "POST"])
def undo():
    if request.method == "GET":
        return jsonify([i.to_dict() for i in engine.undo_stack.peek_all()])
    restored = engine.undo_delete()
    if not restored:
        return jsonify({"error": "Undo stack is empty"}), 400
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO items VALUES (?,?,?,?,?,?,?,?)",
            (restored.item_id, restored.name, restored.category,
             restored.description, restored.location, restored.date,
             restored.report_type, restored.status)
        )
    return jsonify({"ok": True, "restored": restored.to_dict()})


@app.route("/api/search")
def search():
    q = request.args.get("q", "").strip()
    field = request.args.get("field", "name")
    mode = request.args.get("mode", "linear")
    if mode == "hash":
        exact = engine.id_table.get(q) or engine.name_table.get(q)
        return jsonify({
            "mode": "hash",
            "results": [x.to_dict() for x in exact],
            "comparisons": 1 if q else 0,
            "collisions_tracked": engine.name_table.collisions
        })
    matches, comps, ms = linear_search(engine.linked_list.get_all(), q, field)
    return jsonify({
        "mode": "linear",
        "results": [x.to_dict() for x in matches],
        "comparisons": comps,
        "time_ms": ms
    })


@app.route("/api/sort")
def sort_items():
    key = request.args.get("key", "name")
    all_items = engine.linked_list.get_all()
    b_arr, b_comp, b_swaps, b_ms = bubble_sort(all_items, key)
    i_arr, i_comp, i_shifts, i_ms = insertion_sort(all_items, key)
    return jsonify({
        "bubble": {
            "items": [x.to_dict() for x in b_arr],
            "comparisons": b_comp,
            "swaps": b_swaps,
            "time_ms": b_ms
        },
        "insertion": {
            "items": [x.to_dict() for x in i_arr],
            "comparisons": i_comp,
            "shifts": i_shifts,
            "time_ms": i_ms
        }
    })


@app.route("/api/matches/<item_id>")
def matches(item_id):
    item = engine.linked_list.find_by_id(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    return jsonify({
        "lost_item": item.to_dict(),
        "suggestions": engine.find_matches(item)
    })


@app.route("/api/claims", methods=["GET", "POST"])
def claims():
    if request.method == "POST":
        d = request.json
        claim = {
            "item_id": d["item_id"].strip(),
            "claimant_name": d["claimant_name"].strip(),
            "reason": d["reason"].strip(),
            "status": "pending"
        }
        engine.claim_queue.enqueue(claim)
        return jsonify({"ok": True, "claim": claim})
    return jsonify(engine.claim_queue.get_all())


@app.route("/api/claims/process", methods=["POST"])
def process_claim():
    decision = request.json.get("decision", "approved")
    claim = engine.claim_queue.dequeue()
    if not claim:
        return jsonify({"error": "Claim queue is empty"}), 400
    claim["status"] = decision
    if decision == "approved":
        engine.linked_list.update(claim["item_id"], {"status": "returned"})
        engine.rebuild_indexes()
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("UPDATE items SET status='returned' WHERE item_id=?", (claim["item_id"],))
    return jsonify({"ok": True, "processed": claim})


@app.route("/api/benchmark")
def benchmark():
    return jsonify(engine.benchmark((50, 100, 500)))


if __name__ == "__main__":
    app.run(debug=True)
