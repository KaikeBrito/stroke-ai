# entities/patient.py
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from utils.database import Base

class Patient(Base):
    __tablename__ = 'patients'

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False, index=True)
    date_of_birth = Column(Date, nullable=False)
    medical_record_number = Column(String(50), unique=True, nullable=False, index=True)
    cpf = Column(String(14), unique=True, nullable=False, index=True)

    # Guarda quem criou este registro de paciente (auditoria)
    created_by_user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos: um paciente pode ter vários históricos
    clinical_predictions = relationship('ClinicalPrediction', back_populates='patient', cascade="all, delete-orphan")
    image_analyses = relationship('ImageAnalysis', back_populates='patient', cascade="all, delete-orphan")