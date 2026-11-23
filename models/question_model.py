from typing import Dict
from sqlalchemy import Column, Integer, String, Boolean,DateTime,Text,ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
from sqlalchemy.types import Enum as SAEnum
from datetime import datetime
from schemas import QuestionType

class Question(Base):
    __tablename__ = "questions"

    question_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True
    )

    assessment_id = Column(
        Integer,
        ForeignKey(
            "assessments.assessment_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    topic_id = Column(
        Integer,
        ForeignKey(
            "topics.topic_id",
            ondelete="SET NULL"
        ),
        nullable=True,
        index=True
    )

    question_text = Column(
        Text,
        nullable=False
    )

    question_type = Column(
        SAEnum(QuestionType),
        nullable=False
    )

    correct_answer = Column(
        Text,
        nullable=True
    )

    explanation = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    assessment = relationship(
        "Assessment",
        back_populates="questions"
    )

    topic = relationship(
        "Topics"
    )
    options = relationship(
        "MCQOption",
        back_populates="question",
        cascade="all, delete-orphan"
    )

    