from typing import List, Optional
from sqlalchemy.orm import Session

import models
import schemas
import bcrypt as _bcrypt

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def hash_password(plain: str) -> str:
    return _bcrypt.hashpw(plain.encode("utf-8"), _bcrypt.gensalt()).decode("utf-8")

def authenticate_user(
    db: Session, username: str, password: str
) -> Optional[models.User]:
    """Return the User if credentials are valid, else None."""
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        return None
    if not verify_password(password, user.password):
        return None
    return user


def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_repair(db: Session, data: schemas.RepairCreate) -> models.Repair:
    repair = models.Repair(
        user_id     = data.user_id,
        device_name = data.device_name,
        problem     = data.problem,
        status      = data.status,
        image_path  = data.image_path,
    )
    db.add(repair)
    db.commit()
    db.refresh(repair)
    return repair


def get_repair(db: Session, repair_id: int) -> Optional[models.Repair]:
    return (
        db.query(models.Repair)
        .filter(models.Repair.id == repair_id)
        .first()
    )


def get_repairs(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[int] = None,
) -> List[models.Repair]:
    q = db.query(models.Repair)
    if user_id is not None:
        q = q.filter(models.Repair.user_id == user_id)
    return q.order_by(models.Repair.created_at.desc()).offset(skip).limit(limit).all()


def update_repair(
    db: Session, repair_id: int, data: schemas.RepairUpdate
) -> Optional[models.Repair]:
    repair = get_repair(db, repair_id)
    if repair is None:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(repair, field, value)

    db.commit()
    db.refresh(repair)
    return repair


def delete_repair(db: Session, repair_id: int) -> bool:
    repair = get_repair(db, repair_id)
    if repair is None:
        return False
    db.delete(repair)
    db.commit()
    return True
