import logging

from database import SessionLocal
from schemas import QuestionType
from services.assessment_service import AssessmentService

logger = logging.getLogger(__name__)


def generate_assessment_task(
    assessment_id: int,
    user_id: int,
    file_ids: list[int],
    question_type: str,
    num_questions: int,
) -> None:
    # Background tasks must use their own session; the request session is closed
    # as soon as the endpoint returns.
    db = SessionLocal()
    try:
        AssessmentService(db).generate_for_assessment(
            assessment_id=assessment_id,
            user_id=user_id,
            file_ids=file_ids,
            question_type=QuestionType(question_type),
            num_questions=num_questions,
        )
    except Exception:
        logger.exception("Assessment generation task failed: %s", assessment_id)
    finally:
        db.close()
