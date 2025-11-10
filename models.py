# models.py
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    telegram_id = Column(String, unique=True)
    medications = relationship("Medication", back_populates="user")

class Medication(Base):
    __tablename__ = "medications"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    dose_text = Column(String)
    schedule_time = Column(String)  # e.g. "08:00"
    user = relationship("User", back_populates="medications")

class DoseLog(Base):
    __tablename__ = "dose_logs"
    id = Column(Integer, primary_key=True)
    medication_id = Column(Integer, ForeignKey("medications.id"))
    scheduled_time = Column(DateTime)
    taken_time = Column(DateTime, nullable=True)
    status = Column(String, default="pending")  # pending/taken/missed
