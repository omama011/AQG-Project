from fastapi import APIRouter, BackgroundTasks, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
from schemas import TestRequest
from services.assessment_service import AssessmentService
from services.assessment_tasks import generate_assessment_task

router = APIRouter()

@router.post("/tests/generate", status_code=202)
def generate_test(
    request: TestRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    assessment_service = AssessmentService(db)
    assessment = assessment_service.create_pending_assessment(
        user_id=current_user.id,
        file_ids=request.file_ids,
        question_type=request.question_type,
        num_questions=request.num_questions,
    )
    background_tasks.add_task(
        generate_assessment_task,
        assessment_id=assessment.assessment_id,
        user_id=current_user.id,
        file_ids=list(dict.fromkeys(request.file_ids)),
        question_type=request.question_type.value,
        num_questions=request.num_questions,
    )
    return {
        "assessment_id": assessment.assessment_id,
        "status": assessment.status.value,
    }


@router.get("/tests/assessments/{assessment_id}")
def get_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return AssessmentService(db).get_assessment(current_user.id, assessment_id)


@router.get("/tests/assessments")
def list_assessments(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return AssessmentService(db).list_assessments(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )
