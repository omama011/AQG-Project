from sqlalchemy.orm import Session
from fastapi import UploadFile,HTTPException,BackgroundTasks
from utils import generate_unique_filename
from models.file_model import DocFile,FileTypeEnum
from services.file_tasks import process_uploaded_document
from services.r2_storage import R2Storage


ALLOWED_EXTENSIONS = ["pdf", "docx", "txt"]
MAX_FILE_SIZE = 5 * 1024 * 1024   

class FileService:

    
    def __init__(self,db:Session):
        self.db=db
        self._storage = None
        self._doc_vector_service = None

    @property
    def storage(self):
        if self._storage is None:
            self._storage = R2Storage()
        return self._storage

    @property
    def doc_vector_service(self):
        if self._doc_vector_service is None:
            from services.docvector_service import DocumentVectorStore
            self._doc_vector_service = DocumentVectorStore(self.db)
        return self._doc_vector_service


   
    def upload_file(self,user_id:int,file: UploadFile,background_tasks: BackgroundTasks):
        
        #validate type
        self.validate_file(file)

        # generate unique filename
        unique_filename=generate_unique_filename(file.filename)

        file_type=file.filename.split(".")[-1].lower()
        file.file.seek(0, 2)  # move to end
        file_size = file.file.tell()
        file.file.seek(0)
        object_key = f"users/{user_id}/{unique_filename}"
        try:
            self.storage.upload_fileobj(file.file, object_key)
        except Exception as exc:
            raise HTTPException(status_code=502, detail="Failed to upload file to object storage") from exc

        # create document row
        new_file=DocFile(
            user_id=user_id,
            original_filename=file.filename,
            stored_filename=unique_filename,
            file_extension=FileTypeEnum(file_type),
            file_size=file_size,
            # file_path stores the private R2 object key, not a local path.
            file_path=object_key,
            
        )
        try:
            self.db.add(new_file)
            self.db.commit()
            self.db.refresh(new_file)
        except Exception:
            self.db.rollback()
            self.storage.delete_object(object_key)
            raise


        if background_tasks:
            background_tasks.add_task(
                process_uploaded_document,
                new_file.file_id,
                user_id,
                object_key,
                file_type,
                file.filename,
            )

        
        return {
                "message": "File uploaded successfully",
                "file_id": new_file.file_id,
                "original_filename": new_file.original_filename,
                "processing_status": new_file.processing_status.value,
                "processing_error": new_file.processing_error,
                "uploaded_at": new_file.created_at.isoformat() if new_file.created_at else None,
        }

       
        
        # update processed status

    def validate_file(self,file:UploadFile):
        filename=file.filename
        self.validate_filename(filename)
        self.validate_filetype(filename)
        file.file.seek(0, 2)  # move to end
        file_size = file.file.tell()
        file.file.seek(0)
        self.validate_filesize(file_size)
    
    def validate_filename(self,filename:str):
        if not filename:
          raise HTTPException(
                status_code=400,
                detail="Filename missing"
            )
        invalid_chars = ['<', '>', ':', '"', '|', '?', '*', '\\', '/']
        if any(char in filename for char in invalid_chars):
            raise HTTPException(
                status_code=400,
                detail="Filename contains invalid characters"
            )
    def validate_filetype(self,filename:str):
        extension = filename.split(".")[-1].lower()
        if not extension :
           raise HTTPException(
                status_code=400,
                detail="File must have a valid extension"
            )
           

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Allowed: pdf, docx, txt"
            )
    def validate_filesize(self,file_size:int):
       if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="File is empty"
            )
       
       if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail="File exceeds 5 MB limit"
            )
    def get_docs(self, user_id: int):

        documents = (
            self.db.query(DocFile)
            .filter(DocFile.user_id == user_id)
            .order_by(DocFile.created_at.desc())
            .all()
        )

        return [
            {
                "file_id": doc.file_id,
                "filename": doc.original_filename,
                "file_type": doc.file_extension.value,
                "file_size": doc.file_size,
                "is_processed": doc.is_processed,
                "processing_status": doc.processing_status.value,
                "processing_error": doc.processing_error,
                "created_at": doc.created_at,
                "updated_at": doc.updated_at,
            }
            for doc in documents
        ]
    
    def get_doc_by_id(self, user_id: int, file_id: int):

        document = (
            self.db.query(DocFile)
            .filter(
                DocFile.user_id == user_id,
                DocFile.file_id == file_id
            )
            .first()
        )

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        return document

    
    def get_by_ids(self, document_ids: list[int]):

        documents=(
            self.db.query(DocFile)
            .filter(DocFile.file_id.in_(document_ids))
            .all()
        )
        if documents is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Documents not found"
                    )
        return documents

    
    def delete_doc_by_id(self, user_id: int, file_id: int):

        # Find document
        doc = (
            self.db.query(DocFile)
            .filter(
                DocFile.user_id == user_id,
                DocFile.file_id == file_id
            )
            .first()
        )

        if doc is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        object_key = doc.file_path

        # Delete from Pinecone
        self.doc_vector_service.delete_document(file_id)

        # Delete database record
        self.db.delete(doc)
        self.db.commit()

        # Remove the private object after the database row is deleted.
        self.storage.delete_object(object_key)

        return {
            "message": "Document deleted successfully"
        }







        






       
       
        




