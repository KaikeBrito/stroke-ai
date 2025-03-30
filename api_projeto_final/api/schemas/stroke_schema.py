from pydantic import BaseModel, Field


from pydantic import BaseModel, confloat, conint


class PatientData(BaseModel):
    age: confloat(ge=0, le=120)
    avg_glucose_level: confloat(ge=0)
    bmi: confloat(ge=10, le=100)
    gender: str
    hypertension: conint(ge=0, le=1)
    heart_disease: conint(ge=0, le=1)
    work_type: str
    smoking_status: str

    class Config:
        schema_extra = {
            "example": {
                "age": 67,
                "hypertension": 1,
                "heart_disease": 0,
                "avg_glucose_level": 228.69,
                "bmi": 36.6,
                "gender": "Male",
                "work_type": "Private",
                "smoking_status": "formerly smoked",
                "ever_married": "Yes",
                "Residence_type": "Urban",
            }
        }


class PredictionResult(BaseModel):
    probability: float = Field(..., description="Probabilidade de AVC", ge=0.0, le=1.0)
    prediction: int = Field(
        ..., description="Predição binária (0: sem risco, 1: com risco)"
    )
    risk_category: str = Field(
        ..., description="Categoria de risco (Baixo risco ou Alto risco)"
    )

    class Config:
        schema_extra = {
            "example": {
                "probability": 0.85,
                "prediction": 1,
                "risk_category": "Alto risco",
            }
        }
