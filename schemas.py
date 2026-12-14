from pydantic import BaseModel, Field
import datetime


class ClinicalDataCreate(BaseModel):
    patient_name: str = Field(..., min_length=1)
    age: int = Field(..., ge=0, le=120)
    diagnosis: str = Field(..., min_length=1)
    pain_score: int = Field(..., ge=0, le=10)
    heart_rate: int = Field(..., gt=0)
    oxygen_saturation: float = Field(..., ge=0, le=100)


class ClinicalDataRead(ClinicalDataCreate):
    id: int
    recorded_at: datetime.datetime
