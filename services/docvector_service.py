from sqlalchemy.orm import Session
import numpy as np
from config import Config
from pinecone import Pinecone, ServerlessSpec
from langchain_experimental.text_splitter import SemanticChunker
from langchain_community.document_loaders import (
    PyPDFLoader, Docx2txtLoader,TextLoader,CSVLoader, UnstructuredExcelLoader
)
from sentence_transformers import SentenceTransformer
from models.file_model import FileTypeEnum, DocumentProcessingStatus
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from models.file_model import DocFile
from models.topic_model import Topics
from services.topic_discovery_service import TopicDiscoveryService
from schemas import Topic,Chunk
from langchain_huggingface import HuggingFaceEmbeddings
from services.r2_storage import R2Storage

class DocumentVectorStore:
    def __init__(self,db:Session):
        self.db = db
        self.pinecone_api_key = Config.PINECONE_API_KEY
        self.pinecone_environment =  Config.PINECONE_ENVIRONMENT
        self.index_name = Config.PINECONE_DOCUMENT_INDEX
        
        # Initialize Pinecone
        self.pc = Pinecone(api_key=self.pinecone_api_key)

        self.index=self.pc.Index(self.index_name)
        
        # Initialize embeddings
        #self.embeddings = SentenceTransformer("all-MiniLM-L6-v2")
        self.embeddings = HuggingFaceEmbeddings(
                    model_name="BAAI/bge-base-en-v1.5",
                    encode_kwargs={"normalize_embeddings": True},
                )
        
        
        # Text splitter for chunking documents
        # self.text_splitter = RecursiveCharacterTextSplitter(
        #                         chunk_size=1500,
        #                         chunk_overlap=150,
        #                         length_function=len,
        #                         separators=["\n\n", "\n", ". ", " ", ""]
        #                     )
        self.text_splitter = SemanticChunker(
                    embeddings=self.embeddings,
                    breakpoint_threshold_type="percentile",
                    breakpoint_threshold_amount=90,
                    buffer_size=1
                )
        self.topic_discovery=TopicDiscoveryService()
        
    def _load_document(self, file_path: str, file_type: str):
                """Load document based on file type"""
                if file_type.upper() == FileTypeEnum.PDF.name:
                    loader = PyPDFLoader(file_path)
                elif file_type.upper() in [FileTypeEnum.DOCX.name, FileTypeEnum.DOC.name]:
                    loader = Docx2txtLoader(file_path)
                elif file_type.upper() == FileTypeEnum.TXT.name:
                    loader = TextLoader(file_path)
                elif file_type.upper() == FileTypeEnum.CSV.name:
                    loader = CSVLoader(file_path)
                elif file_type.upper() in [FileTypeEnum.XLSX.name, FileTypeEnum.XLS.name]:
                    loader = UnstructuredExcelLoader(file_path)
                else:
                    raise ValueError(f"Unsupported file type: {file_type}")
            
                return loader.load()
    
    def index_document(self,
                            user_id: int,
                            file_id:int,
                            file_path: str,
                            file_type: str,
                            file_name: str):
            documents=self._load_document(file_path,file_type)
            #chunks = self.text_splitter.split_documents(documents)
            chunks = self.text_splitter.create_documents(documents)
            total_chunks = len(chunks)

            if total_chunks == 0:
                    #logger.warning(f"[VECTOR] No content found for file_id={file_id}")
                    return
            texts = [chunk.page_content for chunk in chunks]

            embeddings = self.embeddings.embed_documents(texts)
            vectors = []
            namespace = "AQG-Documents"
            
            for idx, embedding in enumerate(embeddings):
                vectors.append({
                    "id": f"file_{file_name}_chunk_{idx}",
                    "values": embedding.tolist(),
                    "metadata": {
                        "file_id":file_id,
                        "user_id":user_id,
                        "file_name": file_name,
                        "file_type": file_type,
                        "chunk_index": idx,
                        "total_chunks": total_chunks,
                        "text": chunks[idx].page_content,
                        "indexed_at": datetime.utcnow().isoformat()
                    }
                })
            
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i + batch_size]
                self.index.upsert(
                    vectors=batch,
                    namespace=namespace
                )
    def set_processing_status(
        self,
        file_id: int,
        status: DocumentProcessingStatus,
        error_message: str | None = None,
    ):
            file = (
                self.db.query(DocFile)
                .filter(DocFile.file_id == file_id)
                .first()
            )

            if file:
                file.processing_status = status
                file.is_processed = status == DocumentProcessingStatus.COMPLETED
                file.processing_error = error_message
                self.db.commit()
    def _save_topics(self, file_id: int, topics: list[Topic]):
            topic_rows = [
                Topics(
                    document_id=file_id,
                    topic_name=topic.name,
                    keywords=topic.keywords,
                    chunk_ids=topic.chunk_ids,
                    chunk_count=len(topic.chunk_ids),
                )
                for topic in topics
            ]

            self.db.add_all(topic_rows)
            self.db.commit()
    
    def process_document(
            self,
            file_id: int,
            user_id: int,
            file_path: str,
            file_type: str,
            file_name: str
        ):
            self.set_processing_status(file_id, DocumentProcessingStatus.PROCESSING)
            try:
                # file_path is the R2 object key. The loaders below need a local
                # path, so download only for the duration of this task.
                suffix = Path(file_name).suffix
                with TemporaryDirectory(prefix="aqg-document-") as temp_dir:
                    local_path = str(Path(temp_dir) / f"source{suffix}")
                    R2Storage().download_file(file_path, local_path)
                    self._process_local_document(
                        file_id=file_id,
                        user_id=user_id,
                        file_path=local_path,
                        file_type=file_type,
                        file_name=file_name,
                    )
            except Exception:
                self.set_processing_status(
                    file_id,
                    DocumentProcessingStatus.FAILED,
                    "We couldn't process this document. Check the file and try uploading it again.",
                )
                raise

    def _process_local_document(
        self,
        file_id: int,
        user_id: int,
        file_path: str,
        file_type: str,
        file_name: str,
    ):
        documents = self._load_document(file_path, file_type)
        text = "\n\n".join(doc.page_content for doc in documents)
        langchain_chunks = self.text_splitter.create_documents([text])
        chunks = [
            Chunk(
                id=f"file_{file_id}_chunk_{idx}",
                text=chunk.page_content,
                chunk_index=idx,
                total_chunks=len(langchain_chunks),
            )
            for idx, chunk in enumerate(langchain_chunks)
        ]
        embeddings = self.embeddings.embed_documents([chunk.text for chunk in chunks])
        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = np.array(embedding)

        topic_result = self.topic_discovery.discover(chunks=chunks)
        self._save_topics(file_id, topic_result.topics)

        vectors = [
            {
                "id": chunk.id,
                "values": chunk.embedding.tolist(),
                "metadata": {
                    "file_id": file_id,
                    "user_id": user_id,
                    "file_name": file_name,
                    "file_type": file_type,
                    "chunk_id": chunk.id,
                    "chunk_index": chunk.chunk_index,
                    "total_chunks": chunk.total_chunks,
                    "topic_id": chunk.topic_id,
                    "text": chunk.text,
                    "indexed_at": datetime.utcnow().isoformat(),
                },
            }
            for chunk in chunks
        ]
        for i in range(0, len(vectors), 100):
            self.index.upsert(vectors=vectors[i:i + 100], namespace="AQG-Documents")

        self.set_processing_status(file_id, DocumentProcessingStatus.COMPLETED)
    def delete_document(self, file_id: int):

        self.index.delete(
            filter={
                "file_id": file_id
            },
            namespace="AQG-Documents"
        )
         
         
    
        
