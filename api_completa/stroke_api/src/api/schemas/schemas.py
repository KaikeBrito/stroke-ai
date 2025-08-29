# api/schemas.py

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any

from typing import List, Dict

class PatientData(BaseModel):
    """Schema para os dados de entrada do paciente."""
    gender: str = Field(json_schema_extra={"example": "Female"}, description="Gênero do paciente")
    age: float = Field(json_schema_extra={"example": 67.0}, description="Idade do paciente")
    hypertension: int = Field(ge=0, le=1, description="0 = Não, 1 = Sim")
    heart_disease: int = Field(ge=0, le=1, description="0 = Não, 1 = Sim")
    ever_married: str = Field(json_schema_extra={"example": "Yes"}, description="Já foi casado(a)? 'Yes' ou 'No'")
    work_type: str = Field(json_schema_extra={"example": "Private"}, description="Tipo de trabalho")
    residence_type: str = Field(json_schema_extra={"example": "Urban"}, description="'Urban' ou 'Rural'")
    avg_glucose_level: float = Field(json_schema_extra={"example": 228.69}, description="Nível médio de glicose")
    bmi: Optional[float] = Field(None, json_schema_extra={"example": 36.6}, description="Índice de Massa Corporal (IMC)")
    smoking_status: str = Field(json_schema_extra={"example": "formerly smoked"}, description="Status de fumante")

    # Validadores para garantir a qualidade dos dados de entrada
    @field_validator("gender", "work_type", "smoking_status", mode='before')
    @classmethod
    def clean_string_input(cls, v: Any) -> str:
        if isinstance(v, str):
            return v.lower().strip()
        return v

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v: str) -> str:
        allowed = ["male", "female", "other"]
        if v not in allowed:
            raise ValueError(f"gender must be one of {allowed}")
        return v

    @field_validator("ever_married", mode='before')
    @classmethod
    def validate_ever_married(cls, v: str) -> str:
        allowed = ["Yes", "No"]
        v_capitalized = v.capitalize()
        if v_capitalized not in allowed:
            raise ValueError(f"ever_married must be {allowed}")
        return v_capitalized

    @field_validator("work_type")
    @classmethod
    def validate_work_type(cls, v: str) -> str:
        v_normalized = v.replace(" ", "_")
        allowed = ["private", "self-employed", "govt_job", "children", "never_worked"]
        if v_normalized not in allowed:
            raise ValueError(f"work_type must be one of {allowed}")
        return v_normalized

    @field_validator("residence_type", mode='before')
    @classmethod
    def validate_residence_type(cls, v: str) -> str:
        allowed = ["Urban", "Rural"]
        v_capitalized = v.capitalize()
        if v_capitalized not in allowed:
            raise ValueError(f"residence_type must be {allowed}")
        return v_capitalized

    @field_validator("smoking_status")
    @classmethod
    def validate_smoking_status(cls, v: str) -> str:
        allowed = ["formerly smoked", "never smoked", "smokes", "unknown"]
        if v not in allowed:
            raise ValueError(f"smoking_status must be one of {allowed}")
        return v
    
class RiskFactor(BaseModel):
    feature: str
    impact: float

class RiskFactorsResponse(BaseModel):
    positive_contributors: List[RiskFactor]
    negative_contributors: List[RiskFactor]
    
class PredictionResponse(BaseModel):
    """Schema para a resposta da predição."""
    stroke_probability: float = Field(json_schema_extra={"example": 0.9757}, description="Probabilidade de AVC (0 a 1)")
    stroke_risk: str = Field(json_schema_extra={"example": "Alto"}, description="Classificação do risco ('Alto' ou 'Baixo')")
    prediction: int = Field(json_schema_extra={"example": 1}, description="Predição binária (1 = Risco de AVC, 0 = Sem Risco)")
    risk_factors: RiskFactorsResponse

class HealthStatus(BaseModel):
    """Schema para a resposta do endpoint de health check."""
    status: str
    model_loaded: bool
    features_loaded: bool
    preprocessors_loaded: Dict[str, bool]

class FeaturesResponse(BaseModel):
    """Schema para a resposta do endpoint de features."""
    expected_features: list[str]

class ImagePredictionResponse(BaseModel):
    """Schema para a resposta da predição de imagem."""
    predicted_class: str = Field(..., json_schema_extra={"example": "Pneumonia"}, description="A classe com a maior probabilidade.")
    confidence: float = Field(..., json_schema_extra={"example": 0.9875}, description="A confiança da predição (probabilidade).")
    all_probabilities: Dict[str, float] = Field(..., json_schema_extra={"example": {"Normal": 0.0125, "Pneumonia": 0.9875}}, description="Um dicionário com as probabilidades para cada classe.")
