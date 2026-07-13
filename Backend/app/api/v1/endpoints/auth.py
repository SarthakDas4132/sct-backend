from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.auth import Token, UserCreate, UserResponse
from app.services.auth_service import auth_service
from app.models.user import User

router = APIRouter()


@router.post("/login", response_model=Token, summary="Procurement Executive Login")
def login_access_token(
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """
    OAuth2 compatible token login, get an access token for future procurement operations.
    """
    return auth_service.login(db, username=form_data.username, password=form_data.password)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Register Procurement Executive")
def register_user(
    user_in: UserCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new user account (procurement executive).
    """
    return auth_service.register_user(db, user_in=user_in)


@router.get("/me", response_model=UserResponse, summary="Get Current User")
def read_users_me(
    current_user: User = Depends(get_current_user),
):
    """
    Get profile details of the logged-in procurement executive.
    """
    return current_user
