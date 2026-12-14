from sqlalchemy import Column, Integer, String, DateTime, Float
import datetime
from database import Base


class ClinicalData(Base):
    __tablename__ = "clinical_data"

    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    diagnosis = Column(String, nullable=False)
    pain_score = Column(Integer, nullable=False)
    heart_rate = Column(Integer, nullable=False)
    oxygen_saturation = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        """Return a JSON-serializable dictionary."""
        return {
            "id": self.id,
            "patient_name": self.patient_name,
            "age": self.age,
            "diagnosis": self.diagnosis,
            "pain_score": self.pain_score,
            "heart_rate": self.heart_rate,
            "oxygen_saturation": self.oxygen_saturation,
            "recorded_at": self.recorded_at.isoformat(),
        }
