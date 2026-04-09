from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from auth.models import User
from auth.schemas import StatUpdate
from auth.security import decode_access_token
from database.db import get_db
from game.game import play_game
from logic.score import update_score
from logic.xp import update_xp

router = APIRouter(prefix="/menu", tags=["Game Menu"])
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    token = None

    if credentials and credentials.scheme.lower() == "bearer":
        token = credentials.credentials
    elif authorization:
        scheme, _, parsed_token = authorization.partition(" ")
        if scheme.lower() == "bearer" and parsed_token:
            token = parsed_token
        elif authorization.strip():
            token = authorization.strip()

    if not token:
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header.")

    user_id = decode_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return user

@router.get("/play/{user_id}")
def start_game(user_id: int, db: Session = Depends(get_db)):
    return play_game(db, user_id)


@router.patch("/xp", response_model=dict)
def change_xp(
    update: StatUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated_user = update_xp(db, current_user.id, update.amount)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found.")
    return {
        "message": "XP updated successfully.",
        "user_id": updated_user.id,
        "xp": updated_user.xp,
        "score": updated_user.score,
    }


@router.patch("/score", response_model=dict)
def change_score(
    update: StatUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated_user = update_score(db, current_user.id, update.amount)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found.")
    return {
        "message": "Score updated successfully.",
        "user_id": updated_user.id,
        "xp": updated_user.xp,
        "score": updated_user.score,
    }
