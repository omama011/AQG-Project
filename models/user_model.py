from typing import Dict
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from models.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True,autoincrement=True, index=True)
    first_name = Column(String(100),index=True)
    last_name = Column(String(100),index=True)
    email = Column(String(255), unique=True)
    hashed_password = Column(String(255))
    is_active = Column(Boolean, default=True)

    documents = relationship(
        "DocFile",
        back_populates="user"
    )
    assessments = relationship(
        "Assessment",
        back_populates="user",
        cascade="all, delete-orphan"
    )