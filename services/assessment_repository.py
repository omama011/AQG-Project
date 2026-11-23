from sqlalchemy.orm import Session
from fastapi import UploadFile,HTTPException,BackgroundTasks
from utils import generate_unique_filename
import os
import shutil
from models.file_model import DocFile,FileTypeEnum
from services.docvector_service import DocumentVectorStore
from models.assessment_model import AssessmentType, AssessmentStatus, Assessment,AssessmentDocument
from models.question_model import Question
from models.options_model import MCQOption


class AssessmentRepository:
    def __init__(self,db:Session):
            self.db=db

    
    def create_assessment(
      self,
      user_id: int,
      assessment_type: AssessmentType,
      question_count: int,
      status: AssessmentStatus = AssessmentStatus.PENDING,
      ):
      try:
            new_assessment = Assessment(
                  user_id=user_id,
                  assessment_type=assessment_type,
                  question_count=question_count,
                  status=status,
            )

            self.db.add(new_assessment)
            self.db.commit()
            self.db.refresh(new_assessment)

            return {
                  "message": "Assessment created successfully",
                  "assessment_id": new_assessment.assessment_id,
                  "user_id": new_assessment.user_id,
                  "created_at": new_assessment.created_at,
            }

      except Exception:
            self.db.rollback()
            raise

    def add_source_documents(self, assessment_id: int, document_ids: list[int]):
      try:
            source_documents = [
                  AssessmentDocument(
                  assessment_id=assessment_id,
                  document_id=document_id
                  )
                  for document_id in dict.fromkeys(document_ids)
            ]

            self.db.add_all(source_documents)
            self.db.commit()

            return source_documents

      except Exception:
            self.db.rollback()
            raise
    def save_questions(self, assessment_id: int, questions: list[dict]):
      try:
            question_records = []

            for item in questions:
                  question = Question(
                  assessment_id=assessment_id,
                  question_text=item["question_text"],
                  question_type=item["question_type"],
                  correct_answer=item.get("correct_answer"),
                  explanation=item.get("explanation"),
                  )

                  if item.get("options"):
                        question.options = [
                              MCQOption(
                                    option_text=option["option_text"],
                                    is_correct=option["is_correct"],
                              )
                              for option in item["options"]
                        ]

                  question_records.append(question)

            self.db.add_all(question_records)
            self.db.commit()

            return question_records

      except Exception:
            self.db.rollback()
            raise
    

    def get_assessment_by_id(self,user_id,assessment_id):
      assessment = (
        self.db.query(Assessment)
       .filter(
            Assessment.user_id == user_id,
            Assessment.assessment_id == assessment_id
      )
      .first()
      )

      if assessment is None:
            raise HTTPException(
                  status_code=404,
                  detail="Assessment not found"
            )

      return assessment

    def set_status(self, assessment_id: int, status: AssessmentStatus, error_message: str | None = None):
      assessment = self.db.query(Assessment).filter(
            Assessment.assessment_id == assessment_id
      ).first()
      if assessment is None:
            return
      assessment.status = status
      assessment.error_message = error_message
      self.db.commit()

    def get_assessment_with_questions(self, user_id: int, assessment_id: int):
      assessment = self.get_assessment_by_id(user_id, assessment_id)
      return assessment
    
    def get_user_assessments(self, user_id: int, limit: int = 20, offset: int = 0):
      query = self.db.query(Assessment).filter(Assessment.user_id == user_id)
      total = query.count()
      assessments = (
            query.order_by(Assessment.created_at.desc(), Assessment.assessment_id.desc())
            .offset(offset)
            .limit(limit)
            .all()
      )
      return assessments, total
    
    def delete_assessment(self,id):
      assessment = (
            self.db.query(Assessment)
            .filter(
                  Assessment.assessment_id == id
            )
            .first()
            )

      if assessment is None:
            raise HTTPException(
                  status_code=404,
                  detail="Assessment not found"
            )

      # Delete database record
      self.db.delete(assessment)
      self.db.commit()

      return {
      "message": "Assessment deleted successfully"
      }
      
