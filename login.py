from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from . import models, schemas
from .security import create_access_token
import bcrypt

router = APIRouter(prefix="/login", tags=["Login"])

@router.post("/", response_model=schemas.TokenOut)
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid username or password.")
    if not bcrypt.checkpw(user.password.encode('utf-8'), db_user.password.encode('utf-8')):
        raise HTTPException(status_code=400, detail="Invalid username or password.")
    access_token = create_access_token(db_user.id)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": db_user.id,
    }
