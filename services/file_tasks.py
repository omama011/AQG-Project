import logging

from database import SessionLocal
from services.docvector_service import DocumentVectorStore

logger = logging.getLogger(__name__)


def process_uploaded_document(
    file_id: int,
    user_id: int,
    object_key: str,
    file_type: str,
    file_name: str,
) -> None:
    # Request-scoped DB sessions are closed after the upload response. The
    # background task therefore owns a separate session.
    db = SessionLocal()
    try:
        DocumentVectorStore(db).process_document(
            file_id=file_id,
            user_id=user_id,
            file_path=object_key,
            file_type=file_type,
            file_name=file_name,
        )
    except Exception:
        logger.exception("Document processing failed for file_id=%s", file_id)
    finally:
        db.close()
