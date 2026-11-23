from fastapi import APIRouter, Depends,HTTPException,UploadFile, File,BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db 
from services.file_service import FileService
from auth import get_current_user


router = APIRouter()

@router.post("/upload")
async def upload_file(background_tasks: BackgroundTasks,current_user=Depends(get_current_user),db: Session = Depends(get_db),file: UploadFile = File(...)):
    
    try:
       file_service=FileService(db)
       return file_service.upload_file(
            current_user.id,
            file,
            background_tasks=background_tasks
        )
    
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Upload Failed"
        )
    
@router.get("/documents")
async def list_documents(current_user=Depends(get_current_user),db: Session = Depends(get_db)):
    try:
        file_service=FileService(db)

        return file_service.get_docs(current_user.id)
    
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Cannot fetch documents"
        )
    
@router.get("/doc/{file_id}")
async def get_doc_by_id(file_id:int,current_user=Depends(get_current_user),db: Session = Depends(get_db)):
    try:
        file_service=FileService(db)

        return file_service.get_doc_by_id(current_user.id,file_id)
    
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch document"
        )

@router.delete("/delete-doc/{file_id}")
async def delete_doc(file_id:int,current_user=Depends(get_current_user),db: Session = Depends(get_db)):
    try:
        file_service=FileService(db)
        return file_service.delete_doc_by_id(current_user.id,file_id)
    
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document"
        )
    

# @router.post("/upload")
# async def upload_file(
#     background_tasks: BackgroundTasks,
#     current_user=Depends(get_current_user),
#     db: Session = Depends(get_db),
#     file: UploadFile = File(...)
# ):
#     print("Reached endpoint")

#     file_service = FileService(db)

#     print("Created FileService")

#     result = file_service.upload_file(
#         current_user.id,
#         file,
#         background_tasks=background_tasks
#     )

#     print("Upload completed")

#     return result