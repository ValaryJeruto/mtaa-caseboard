# backend/app/models.py
from sqlalchemy import Column, Integer, String
from .db import Base

class Issue(Base):
    __tablename__ = "issues"
    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, nullable=False)
    location = Column(String, nullable=False)
    zone = Column(String, nullable=True)
    category = Column(String, nullable=True)
    urgency = Column(String, nullable=True)
    status = Column(String, nullable=True)
    agent = Column(String, nullable=True)
    created_at = Column(String, nullable=True)
