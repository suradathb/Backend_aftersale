from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db.session import get_db
from app.models.domain import User
from app.schemas.domain import LoginIn, TokenOut, UserOut
from app.core.security import verify_password, create_access_token
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# @router.post("/login", response_model=TokenOut)
# def login(payload: LoginIn, db: Session = Depends(get_db)):
#     user = db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
#     if not user or not verify_password(payload.password, user.hashed_password):
#         raise HTTPException(status_code=401, detail="Invalid email or password")
#     return TokenOut(access_token=create_access_token(user.email))
@router.post("/login", response_model=TokenOut)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.execute(
        select(User).where(User.email == form_data.username)
    ).scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return TokenOut(access_token=create_access_token(user.email))

@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
