from sqlalchemy.orm import Session

from app.db.models.user import User


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def list_users(db: Session) -> list[User]:
    return db.query(User).order_by(User.created_at.desc()).all()


def create_user(db: Session, *, name: str, username: str, email: str, password_hash: str, role: str) -> User:
    u = User(name=name, username=username, email=email, password_hash=password_hash, role=role)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def set_user_disabled(db: Session, user_id: int, disabled: bool) -> User:
    u = get_user_by_id(db, user_id)
    if not u:
        raise ValueError("User not found")
    u.disabled = bool(disabled)
    db.commit()
    db.refresh(u)
    return u


def delete_user(db: Session, user_id: int) -> None:
    u = get_user_by_id(db, user_id)
    if not u:
        raise ValueError("User not found")
    db.delete(u)
    db.commit()

