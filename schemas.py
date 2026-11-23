from pydantic import BaseModel
from enum import Enum
from dataclasses import dataclass
import numpy as np

class QuestionType(str, Enum):
    MCQ = "mcq"
    SUBJECTIVE = "subjective"

class UserRegistration(BaseModel):
    first_name:str
    last_name:str
    email:str
    password:str

class TokenData(BaseModel):
    email:str

class UserLogin(BaseModel):
    email:str
    password:str

class TestRequest(BaseModel):
    file_ids:list[int]
    question_type: QuestionType
    num_questions:int


class MCQQuestion(BaseModel):
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str


class MCQResponse(BaseModel):
    questions: list[MCQQuestion]

@dataclass
class Chunk:
    id: str
    text: str
    chunk_index: int
    total_chunks: int
    topic_id: str | None = None
    embedding: np.ndarray | None = None

@dataclass
class Topic:
    id: str
    name: str
    keywords: list[str]
    chunk_ids: list[str]
    chunk_count: int

@dataclass
class TopicDiscoveryResult:
    topics: list[Topic]
    #chunk_topic_map: dict[str, str]