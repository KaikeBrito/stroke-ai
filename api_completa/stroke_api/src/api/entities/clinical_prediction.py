# entities/clinical_prediction.py
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from utils.database import Base

class ClinicalPrediction(Base):
    __tablename__ = 'clinical_predictions'

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    patient_id = Column(Integer, ForeignKey('patients.id'), nullable=False)
    patient = relationship('Patient', back_populates='clinical_predictions')
    
    # Adicione aqui todos os seus campos de input
    age = Column(Float, nullable=False)
    hypertension = Column(Integer, nullable=False)
    heart_disease = Column(Integer, nullable=False)
    avg_glucose_level = Column(Float, nullable=False)
    bmi = Column(Float, nullable=True)
    gender = Column(String, nullable=False)
    work_type = Column(String, nullable=False)
    ever_married = Column(String, nullable=False)
    residence_type = Column(String, nullable=False)
    smoking_status = Column(String, nullable=False)

    stroke_probability = Column(Float, nullable=False)
    stroke_risk = Column(String(50), nullable=False)

    user = relationship('User', back_populates='clinical_predictions')
   
    