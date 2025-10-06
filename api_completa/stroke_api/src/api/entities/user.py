# entities/user.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone
import enum
from utils.database import Base

class UserRole(enum.Enum):
    ADMIN = 'admin'
    DOCTOR = 'doctor'
    RESEARCHER = "researcher"

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    hashed_password = Column(String(256), nullable=False)
    full_name = Column(String(120), nullable=True)
    role = Column(SQLAlchemyEnum(UserRole), default=UserRole.DOCTOR, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False) 
    is_verified = Column(Boolean, default=False, nullable=False) 
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login_at = Column(DateTime, nullable=True)

    clinical_predictions = relationship('ClinicalPrediction', back_populates='user', cascade="all, delete-orphan")
    image_analyses = relationship('ImageAnalysis', back_populates='user', cascade="all, delete-orphan")

    def update_last_login(self):
        self.last_login = datetime.now(timezone.utc)

    def set_password(self, password):
        self.hashed_password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.hashed_password, password)

    def update_last_login(self):
        self.last_login_at = datetime.now(timezone.utc)