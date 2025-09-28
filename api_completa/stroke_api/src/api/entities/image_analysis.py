# entities/image_analysis.py
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from utils.database import Base

class ImageAnalysis(Base):
    __tablename__ = 'image_analyses'

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    patient_id = Column(Integer, ForeignKey('patients.id'), nullable=False)
    patient = relationship('Patient', back_populates='image_analyses')
    
    image_identifier = Column(String(256), nullable=False)
    predicted_class = Column(String(80), nullable=False)
    confidence = Column(Float, nullable=False)
    has_stroke = Column(Boolean, nullable=False)
    stroke_type = Column(String(80), nullable=False)
    all_probabilities = Column(JSON, nullable=True)
    anomaly_details = Column(JSON, nullable=True)

    user = relationship('User', back_populates='image_analyses')