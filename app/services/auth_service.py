from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.auth import UserCreate, Token
from app.repositories.user_repository import user_repo
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.exceptions import AuthenticationException, DuplicateEntityException


class AuthService:
    def authenticate_user(self, db: Session, username: str, password: str) -> Optional[User]:
        user = user_repo.get_by_username(db, username=username)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def login(self, db: Session, username: str, password: str) -> Token:
        user = self.authenticate_user(db, username, password)
        if not user or not user.is_active:
            raise AuthenticationException("Incorrect username or password")
        access_token = create_access_token(subject=user.id)
        return Token(access_token=access_token, token_type="bearer")

    def register_user(self, db: Session, user_in: UserCreate) -> User:
        if user_repo.get_by_username(db, username=user_in.username):
            raise DuplicateEntityException(f"User with username '{user_in.username}' already exists.")
        if user_repo.get_by_email(db, email=user_in.email):
            raise DuplicateEntityException(f"User with email '{user_in.email}' already exists.")

        hashed_pwd = get_password_hash(user_in.password)
        db_user = User(
            username=user_in.username,
            email=user_in.email,
            full_name=user_in.full_name,
            hashed_password=hashed_pwd,
            is_active=True,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user


auth_service = AuthService()
