from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import Config
from urllib.parse import quote_plus
#from models.base import Base


encoded_password = quote_plus(Config.DB_PASSWORD)

SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://"
    f"{Config.DB_USER_NAME}:"
    f"{encoded_password}@"
    f"{Config.DB_SERVER_URL}:"
    f"{Config.DB_PORT}/"
    f"{Config.DB_NAME}"
)

# SQLALCHEMY_DATABASE_URL = f'mysql+mysqlconnector://{Config.DB_USER_NAME}:{Config.DB_PASSWORD}@{Config.DB_SERVER_URL}:{Config.DB_PORT}/{Config.DB_NAME}'
#SQLALCHEMY_DATABASE_URL = f'mysql+pymysql://{Config.DB_USER_NAME}:{Config.DB_PASSWORD}@{Config.DB_SERVER_URL}:{Config.DB_PORT}/{Config.DB_NAME}'



engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()