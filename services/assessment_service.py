from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.assessment_model import Assessment, AssessmentStatus, AssessmentType
from models.file_model import DocFile
from models.topic_model import Topics
from schemas import QuestionType
from services.assessment_repository import AssessmentRepository
from services.chunk_retriver import ChunkRetriever
from services.mcq_generator import MCQGenerator
from services.subjective_generator import SubjectiveGenerator


class AssessmentService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = AssessmentRepository(db)
        self.chunk_retriever = ChunkRetriever()
        self.mcq_generator = MCQGenerator()
        self.subjective_generator = SubjectiveGenerator()

    def create_pending_assessment(
        self,
        user_id: int,
        file_ids: list[int],
        question_type: QuestionType,
        num_questions: int,
    ) -> Assessment:
        selected_file_ids = self._validate_request(user_id, file_ids, num_questions)
        assessment_type = self._assessment_type(question_type)
        assessment = Assessment(
            user_id=user_id,
            assessment_type=assessment_type,
            question_count=num_questions,
            status=AssessmentStatus.PENDING,
        )
        self.db.add(assessment)
        self.db.flush()
        self.repository.add_source_documents(assessment.assessment_id, selected_file_ids)
        self.db.refresh(assessment)
        return assessment

    def generate_for_assessment(
        self,
        assessment_id: int,
        user_id: int,
        file_ids: list[int],
        question_type: QuestionType,
        num_questions: int,
    ) -> None:
        """Perform the slow generation work for an already-persisted assessment."""
        try:
            # Persist this transition before validation, retrieval, or the LLM call
            # so clients polling the assessment can see that the worker has started.
            self.repository.set_status(assessment_id, AssessmentStatus.PROCESSING)
            selected_file_ids = self._validate_request(user_id, file_ids, num_questions)
            topics = self.db.query(Topics).filter(
                Topics.document_id.in_(selected_file_ids)
            ).all()
            chunk_ids = list(dict.fromkeys(
                chunk_id for topic in topics for chunk_id in topic.chunk_ids
            ))
            chunks = self.chunk_retriever.retrieve_chunks(chunk_ids)
            if not chunks:
                raise ValueError("No indexed document content is available for generation")

            if question_type == QuestionType.MCQ:
                generated_questions = self.mcq_generator.generate_mcqs(
                    chunks=chunks, question_count=num_questions
                )
                questions_to_save = [
                    {
                        "question_text": item["question"],
                        "question_type": question_type,
                        "correct_answer": item["options"][item["correct_option"]],
                        "explanation": item["explanation"],
                        "options": [
                            {
                                "option_text": option_text,
                                "is_correct": option_key == item["correct_option"],
                            }
                            for option_key, option_text in item["options"].items()
                        ],
                    }
                    for item in generated_questions
                ]
            elif question_type == QuestionType.SUBJECTIVE:
                generated_questions = self.subjective_generator.generate_questions(
                    chunks=chunks, question_count=num_questions
                )
                questions_to_save = [
                    {
                        "question_text": item["question"],
                        "question_type": question_type,
                        "correct_answer": item["correct_answer"],
                        "explanation": item["explanation"],
                    }
                    for item in generated_questions
                ]
            else:
                raise ValueError(f"Unsupported question type: {question_type}")

            self.repository.save_questions(assessment_id, questions_to_save)
            self.repository.set_status(assessment_id, AssessmentStatus.COMPLETED)
        except Exception as exc:
            self.db.rollback()
            self.repository.set_status(
                assessment_id,
                AssessmentStatus.FAILED,
                error_message=str(exc)[:2000],
            )

    def get_assessment(self, user_id: int, assessment_id: int) -> dict:
        assessment = self.repository.get_assessment_with_questions(user_id, assessment_id)
        return {
            "assessment_id": assessment.assessment_id,
            "assessment_type": assessment.assessment_type.value,
            "question_count": assessment.question_count,
            "status": assessment.status.value,
            "error_message": assessment.error_message,
            "questions": [
                {
                    "question_id": question.question_id,
                    "question_text": question.question_text,
                    "question_type": question.question_type.value,
                    "correct_answer": question.correct_answer,
                    "explanation": question.explanation,
                    "options": [
                        {"option_text": option.option_text, "is_correct": option.is_correct}
                        for option in question.options
                    ],
                }
                for question in assessment.questions
            ] if assessment.status == AssessmentStatus.COMPLETED else [],
        }

    def list_assessments(self, user_id: int, limit: int = 20, offset: int = 0) -> dict:
        assessments, total = self.repository.get_user_assessments(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )
        return {
            "items": [
                {
                    "assessment_id": assessment.assessment_id,
                    "assessment_type": assessment.assessment_type.value,
                    "question_count": assessment.question_count,
                    "status": assessment.status.value,
                    "error_message": assessment.error_message,
                    "created_at": assessment.created_at,
                }
                for assessment in assessments
            ],
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    def _validate_request(self, user_id: int, file_ids: list[int], num_questions: int) -> list[int]:
        if not file_ids:
            raise HTTPException(status_code=400, detail="At least one document must be selected")
        if num_questions <= 0:
            raise HTTPException(status_code=400, detail="num_questions must be greater than zero")

        selected_file_ids = list(dict.fromkeys(file_ids))
        files = self.db.query(DocFile).filter(
            DocFile.user_id == user_id,
            DocFile.file_id.in_(selected_file_ids),
        ).all()
        found_file_ids = {file.file_id for file in files}
        missing_file_ids = [file_id for file_id in selected_file_ids if file_id not in found_file_ids]
        if missing_file_ids:
            raise HTTPException(status_code=404, detail=f"Documents not found: {missing_file_ids}")
        unprocessed_files = [file.original_filename for file in files if not file.is_processed]
        if unprocessed_files:
            raise HTTPException(status_code=400, detail=f"Documents are still processing: {unprocessed_files}")
        return selected_file_ids

    @staticmethod
    def _assessment_type(question_type: QuestionType) -> AssessmentType:
        if question_type == QuestionType.MCQ:
            return AssessmentType.MCQ
        if question_type == QuestionType.SUBJECTIVE:
            return AssessmentType.SUBJECTIVE
        raise HTTPException(status_code=400, detail=f"Unsupported question type: {question_type}")
