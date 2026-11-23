from typing import Dict
from sqlalchemy import Column, Integer, String, Boolean,DateTime,Text,ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
from sqlalchemy.types import Enum as SAEnum
from datetime import datetime

class MCQOption(Base):
    __tablename__ = "mcq_options"

    option_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    question_id = Column(
        Integer,
        ForeignKey(
            "questions.question_id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    option_text = Column(
        Text,
        nullable=False
    )

    is_correct = Column(
        Boolean,
        default=False,
        nullable=False
    )

    question = relationship(
        "Question",
        back_populates="options"
    )