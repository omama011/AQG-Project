from sqlalchemy import Column, Integer, String, Boolean,DateTime
from sqlalchemy.orm import relationship
from models.base import Base

class TestQuestion(Base):
    __tablename__ = "test_questions"

    id = Column(Integer, primary_key=True)

    test_id = Column(Integer)

    question_id = Column(Integer)