from flask import Flask, render_template, request, jsonify
from datetime import datetime

# ------------------ Data Model Classes ------------------

class ParkingSlot:
    """Represents a single parking slot."""
    def __init__(self, slot_number):
        self.slot_number = slot_number
        self.status = "empty"
        self.plate = None
        self.car_model = None
        self.parked_at = None
        self.history = []  # new attribute for cohesion

    def park_car(self, plate, model):
        if self.status == "occupied":
            return False, "Slot already occupied!"
        self.status = "occupied"
        self.plate = plate
        self.car_model = model
        self.parked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.history.append("park")  # direct access instead of add_history()
        return True, f"Car parked in slot {self.slot_number}"

    def remove_car(self):
        if self.status == "empty":
            return False, "Slot is already empty!"
        self.status = "empty"
        self.plate = None
        self.car_model = None
        self.parked_at = None
        self.history.append("remove")  # direct access
        return True, "Car removed successfully"


class ParkingLot:
    """Represents a collection of parking slots."""
    def __init__(self, total_slots=10):
        self.slots = [ParkingSlot(i + 1) for i in range(total_slots)]
        self.recent_action = None  # new attribute

    def get_summary(self):
        total = len(self.slots)
        occupied = sum(1 for s in self.slots if s.status == "occupied")
        empty = total - occupied
        self.recent_action = "summary"  # direct access instead of update_recent_action()
        return total, occupied, empty

    def find_slot(self, slot_number=None, plate=None):
        for s in self.slots:
            if (slot_number and s.slot_number == slot_number) or (plate and s.plate == plate):
                return s
        return None


class ParkingSystemApp:
    """Encapsulates the Flask app and routes."""
    def __init__(self):
        self.app = Flask(__name__)
        self.parking_lot = ParkingLot()
        self.start_time = datetime.now()  # new attribute
        self.log = []  # internal log for cohesion
        self.register_routes()

    def register_routes(self):
        app = self.app

        @app.route("/")
        def index():
            total, occupied, empty = self.parking_lot.get_summary()
            self.log.append("Index page viewed")  # direct attribute access
            return render_template(
                "index.html",
                total=total,
                occupied=occupied,
                empty=empty,
                slots=self.parking_lot.slots
            )

        @app.route("/park", methods=["POST"])
        def park():
            data = request.get_json()
            slot_number = int(data.get("slot_number"))
            plate = data.get("plate")
            model = data.get("model")

            slot = self.parking_lot.find_slot(slot_number)
            if not slot:
                return jsonify({"success": False, "message": "Invalid slot number"})

            success, msg = slot.park_car(plate, model)
            self.log.append(f"Park attempt: {msg}")  # direct access
            return jsonify({"success": success, "message": msg})

        @app.route("/remove", methods=["POST"])
        def remove():
            data = request.get_json()
            slot_number = data.get("slot_number")
            plate = data.get("plate")

            slot = self.parking_lot.find_slot(slot_number=int(slot_number) if slot_number else None, plate=plate)
            if not slot:
                return jsonify({"success": False, "message": "Car/slot not found"})

            success, msg = slot.remove_car()
            self.log.append(f"Remove attempt: {msg}")  # direct access
            return jsonify({"success": success, "message": msg})

        @app.route("/slots")
        def get_slots():
            total, occupied, empty = self.parking_lot.get_summary()
            return jsonify({
                "slots": [vars(s) for s in self.parking_lot.slots],
                "total": total,
                "occupied": occupied,
                "empty": empty
            })

    def run(self):
        self.app.run(debug=True)


# ------------------ Main Entry ------------------

if __name__ == "__main__":
    app_instance = ParkingSystemApp()
    app_instance.run()
