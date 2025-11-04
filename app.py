from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

# ---- In-memory slot data (you can use a database or JSON file instead) ----
SLOTS = [
    {"slot_number": i + 1, "status": "empty", "plate": None, "car_model": None, "parked_at": None}
    for i in range(10)
]

# ------------------ Helper Functions ------------------
def get_summary():
    total = len(SLOTS)
    occupied = sum(1 for s in SLOTS if s["status"] == "occupied")
    empty = total - occupied
    return total, occupied, empty

# ------------------ Routes ------------------
@app.route("/")
def index():
    total, occupied, empty = get_summary()
    return render_template("index.html", total=total, occupied=occupied, empty=empty, slots=SLOTS)

@app.route("/park", methods=["POST"])
def park():
    data = request.get_json()
    slot_number = int(data.get("slot_number"))
    plate = data.get("plate")
    model = data.get("model")

    for s in SLOTS:
        if s["slot_number"] == slot_number:
            if s["status"] == "occupied":
                return jsonify({"success": False, "message": "Slot already occupied!"})
            s["status"] = "occupied"
            s["plate"] = plate
            s["car_model"] = model
            s["parked_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return jsonify({"success": True, "message": f"Car parked in slot {slot_number}"})

    return jsonify({"success": False, "message": "Invalid slot number"})

@app.route("/remove", methods=["POST"])
def remove():
    data = request.get_json()
    slot_number = data.get("slot_number")
    plate = data.get("plate")

    found = False
    for s in SLOTS:
        if (slot_number and s["slot_number"] == int(slot_number)) or (plate and s["plate"] == plate):
            if s["status"] == "empty":
                return jsonify({"success": False, "message": "Slot is already empty!"})
            s["status"] = "empty"
            s["plate"] = None
            s["car_model"] = None
            s["parked_at"] = None
            found = True
            break

    if not found:
        return jsonify({"success": False, "message": "Car/slot not found"})
    return jsonify({"success": True, "message": "Car removed successfully"})

@app.route("/slots")
def get_slots():
    total, occupied, empty = get_summary()
    return jsonify({
        "slots": SLOTS,
        "total": total,
        "occupied": occupied,
        "empty": empty
    })

if __name__ == "__main__":
    app.run(debug=True)