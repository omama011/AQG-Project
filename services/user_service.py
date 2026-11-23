from fastapi import HTTPException
from models.user_model import User
from sqlalchemy.orm import Session
from auth import verify_password,get_password_hash

def authenticate_user(
    db,
    email,
    password
):
    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if not user:
        return None

    if not verify_password(
        password,
        user.hashed_password
    ):
        return None

    return user

class UserService:

    def __init__(self, db: Session):
        self.db = db


    @staticmethod
    def register_user(db, user_data):

        # Check if email exists
        existing_user = (
            db.query(User)
            .filter(User.email == user_data.email)
            .first()
        )

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        # Hash password
        hashed_password = get_password_hash(
            user_data.password
        )

        # Create user
        new_user = User(
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            email=user_data.email,
            hashed_password=hashed_password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User registered successfully"
        }
    def authenticate_user(self,email,password):
        user = (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        )

        if not user:
            return None

        if not verify_password(
            password,
            user.hashed_password
        ):
            return None

        return user
    def get_user_by_email(self,email):
        
        try:
            user = (
                self.db.query(User)
                .filter(User.email == email)
                .first()
            )
            if not user:
                    raise ValueError(f"User with email '{email}' not found")
            return user
        except Exception as e:
            raise e
        
