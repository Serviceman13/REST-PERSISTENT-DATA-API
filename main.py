import json
from pathlib import Path

from flask import Flask, request, jsonify, g
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from database import engine, SessionLocal, Base
from models import ClinicalData
from schemas import ClinicalDataCreate, ClinicalDataRead

app = Flask(__name__)

# Create tables on startup
Base.metadata.create_all(bind=engine)

# JSON Lines file
DATA_FILE = Path("data/clinical_data.jsonl")
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)


def append_to_file(record: dict):
    """Append a clinical record to the JSON Lines file."""
    with DATA_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


# Session per request
@app.before_request
def create_session():
    g.db = SessionLocal()


@app.teardown_appcontext
def shutdown_session(exception=None):
    db = getattr(g, "db", None)
    if db is not None:
        db.close()


# POST - Create a new record
@app.route("/clinical/", methods=["POST"])
def create_record():
    try:
        payload = request.get_json()
        clinical_data = ClinicalDataCreate(**payload)
    except Exception as exc:
        return jsonify({"detail": str(exc)}), 400

    db: Session = g.db

    db_item = ClinicalData(
        patient_name=clinical_data.patient_name,
        age=clinical_data.age,
        diagnosis=clinical_data.diagnosis,
        pain_score=clinical_data.pain_score,
        heart_rate=clinical_data.heart_rate,
        oxygen_saturation=clinical_data.oxygen_saturation,
    )

    try:
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
    except SQLAlchemyError:
        db.rollback()
        app.logger.exception("Database error")
        return jsonify({"error": "Database error"}), 500

    file_record = db_item.to_dict()

    try:
        append_to_file(file_record)
    except OSError:
        app.logger.exception("File storage error")
        return jsonify({"error": "Database saved, file write failed"}), 500

    return jsonify(file_record), 201


# GET - Retrieve all records
@app.route("/clinical/", methods=["GET"])
def read_records():
    db: Session = g.db
    records = db.query(ClinicalData).all()
    result = [r.to_dict() for r in records]
    return jsonify(result), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
