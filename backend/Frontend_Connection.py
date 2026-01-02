from flask import Flask, jsonify, request
from flask_cors import CORS
import threading
import shutil
from database.person_repository import PersonRepository
from database.relation_repository import RelationRepository
from models.person import Person
from models.relation import Relation
from networking.networking import peer_module

app = Flask(__name__)

CORS(app, resources={r"/api/*": {"origins": "*"}})

@app.route("/api/person", methods=["GET"])
def get_all():
    """fetch_all_persons"""
    repository = PersonRepository()
    people = repository.get_all()
    repository.close()
    return jsonify([x.__dict__ for x in people])


@app.route("/api/person", methods=["POST"])
def add_person():
    """insert_person"""
    data = request.get_json()

    required_fields = ["first_name", "last_name"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields: first_name, last_name"}), 400

    clean_data = {k: (v if v != "" else None) for k, v in data.items()}

    person = Person(
        first_name=clean_data.get("first_name"),
        middle_name=clean_data.get("middle_name"),
        last_name=clean_data.get("last_name"),
        maiden_name=clean_data.get("maiden_name"),
        birthday=clean_data.get("birthday"),
        sex=clean_data.get("sex"),
        birth_location=clean_data.get("birth_location"),
        death_date=clean_data.get("death_date"),
        death_location=clean_data.get("death_location"),
        country_of_origin=clean_data.get("country_of_origin"),
        education_degree=clean_data.get("education_degree"),
        misc_info=clean_data.get("misc_info"),
    )

    repository = PersonRepository()
    person_id=repository.insert(person)
    new_person = repository.get_by_id(person_id)
    repository.close()

    return jsonify(new_person.__dict__), 201

@app.route("/api/relationship", methods=["GET"])
def get_relationships():
    repository = RelationRepository()
    relationships = repository.get_all()
    repository.close()
    return jsonify([x.__dict__ for x in relationships])

@app.route("/api/relationship", methods=["POST"])
def add_relationship():
    data=request.get_json()
    print(data['relation'])

    relation = Relation(
        person1_id=int(data["child_id"]),
        person2_id=int(data["parent_id"]),
        relation=data["relation"]
    )

    repository=RelationRepository()
    repository.insert(relation)
    repository.close()

    return jsonify({"message": "Relationship added successfully"}), 201

@app.route("/api/connect", methods=["POST"])
def connect():
    """trade data"""
    data = request.get_json()

    result = {"error": None}

    def run_peer_module():
        try:
            peer_module(int(data["mode"]))
        except Exception as e:
            result["error"] = str(e)
            
    thread = threading.Thread(target=run_peer_module)
    thread.daemon = True
    thread.start()

    TIMEOUT_SECONDS = 60
    thread.join(TIMEOUT_SECONDS)

    if thread.is_alive():
        shutil.rmtree('temp')
        print("ERROR: peer_module() timed out")
        return jsonify({"error": "Timeout during database transfer"}), 408
    
    if result["error"]:
        print("ERROR inside peer_module:", result["error"])
        return jsonify({"error": "Database transfer failed"}), 400

    return jsonify({"message": "Databases transferred successfully"}), 200

@app.route("/api/check", methods=["GET"])
def quick_check():
    """check if working"""
    return jsonify({"status":"ok"}), 200



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)