
from fastapi import HTTPException


class DocumentValidator:
    def __init__(self, document_repository, topic_repository):
        self.document_repository = document_repository
        self.topic_repository = topic_repository

    def validate_documents(
        self,
        document_ids: list[int],
        user_id: int,
    ):
        # 1. Validate input
        if not document_ids:
            raise HTTPException(
                status_code=400,
                detail="At least one document must be selected."
            )

        # 2. Reject duplicate IDs
        if len(document_ids) != len(set(document_ids)):
            raise HTTPException(
                status_code=400,
                detail="Duplicate document IDs are not allowed."
            )

        # 3. Fetch all requested documents
        documents = self.document_repository.get_by_ids(document_ids)

        # 4. Check whether every requested document exists
        if len(documents) != len(document_ids):
            raise HTTPException(
                status_code=404,
                detail="One or more selected documents do not exist."
            )

        # 5. Check ownership and processing status
        for document in documents:
            if document.user_id != user_id:
                raise HTTPException(
                    status_code=404,
                    detail="One or more selected documents do not exist."
                )

            if not document.is_processed:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Document '{document.original_filename}' "
                        "has not finished processing."
                    )
                )

        # 6. Check that every document has topics
        topics = self.topic_repository.get_by_document_ids(document_ids)

        documents_with_topics = {
            topic.document_id for topic in topics
        }

        documents_without_topics = [
            document.original_filename
            for document in documents
            if document.file_id not in documents_with_topics
        ]

        if documents_without_topics:
            raise HTTPException(
                status_code=400,
                detail=(
                    "No topics found for the following documents: "
                    + ", ".join(documents_without_topics)
                )
            )

        return {
            "documents": documents,
            "topics": topics,
        }
