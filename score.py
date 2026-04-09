from sqlalchemy.orm import Session
from auth.models import User

def update_score(db: Session, user_id: int, amount: int):
    user = db.query(User).filter(User.id == user_id).first()
    
    if user:
        user.score += amount
        db.commit()
        db.refresh(user)
        return user
    
    return None