import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY :str=os.getenv("SECRET_KEY")
    DB_USER_NAME : str = os.getenv("DB_USER_NAME")
    DB_PASSWORD : str = os.getenv("DB_PASSWORD")
    DB_SERVER_URL : str = os.getenv("DB_SERVER_URL")
    DB_PORT : str = os.getenv("DB_PORT")
    DB_NAME : str = os.getenv("DB_NAME")
    PINECONE_API_KEY : str = os.getenv("PINECONE_API_KEY")
    PINECONE_DOCUMENT_INDEX: str = os.getenv("PINECONE_DOCUMENT_INDEX")
    PINECONE_ENVIRONMENT: str = os.getenv("PINECONE_ENVIRONMENT")
    R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")
    R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
    R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
    R2_BUCKET = os.getenv("R2_BUCKET")
    CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
    CLOUDFLARE_EMBEDDING_MODEL = os.getenv(
        "CLOUDFLARE_EMBEDDING_MODEL",
        "@cf/baai/bge-base-en-v1.5",
    )
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000,"
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]
