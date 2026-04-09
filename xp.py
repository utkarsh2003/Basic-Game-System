from sqlalchemy.orm import Session
from auth.models import User

def update_xp(db: Session, user_id: int, amount: int):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.xp += amount
        db.commit()
        db.refresh(user)
        return user
    return None
