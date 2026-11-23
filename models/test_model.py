from typing import Dict
from sqlalchemy import Column, Integer, String, Boolean,DateTime,ForeignKey
from sqlalchemy.types import Enum as SAEnum
from sqlalchemy.orm import relationship
from models.base import Base
from datetime import datetime
from schemas import QuestionType

class Test(Base):
    __tablename__ = "tests"

    test_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    question_count = Column(
        Integer,
        nullable=False
    )

    question_type = Column(
    SAEnum(QuestionType),
    nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    questions = relationship(
    "Question",
    back_populates="test",
    cascade="all, delete-orphan"
    )