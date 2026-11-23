from sqlalchemy.orm import Session
from models.topic_model import Topics
from fastapi import HTTPException


class TopicRepository:
    def __init__(self,db:Session):
            self.db=db

    def get_by_id(self, topic_id: int):
        topic=(
             self.db.query(Topics)
                         .filter(
                         Topics.topic_id == topic_id
        ).first()
        )
        if topic is None:
                    raise HTTPException(
                          status_code=404,
                          detail="Topic does not exist"
                    )
        
        return topic

    def get_by_document_id(self, document_id: int):
        topic=(
              self.db.query(Topics)
                     .filter(
                           Topics.document_id==document_id
                     ).all()
        )
        if topic is None:
                raise HTTPException(
                        status_code=404,
                        detail="Topic does not exist"
                )
                
        return topic



    def get_by_document_ids(self, document_ids: list[int]):
        if not document_ids:
            return []

        topics = (
            self.db.query(Topics)
            .filter(Topics.document_id.in_(document_ids))
            .all()
        )

        return topics