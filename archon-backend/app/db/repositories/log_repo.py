from sqlalchemy.orm import Session

from app.db.models.log_record import LogRecord


def add_log(db: Session, *, level: str, context: str, message: str, actor_email: str | None = None) -> LogRecord:
    rec = LogRecord(level=level, context=context, message=message, actor_email=actor_email)
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


def list_logs(db: Session, *, level: str | None = None, query: str | None = None, limit: int = 50) -> list[LogRecord]:
    q = db.query(LogRecord)
    if level:
        q = q.filter(LogRecord.level == level)
    if query:
        like = f"%{query}%"
        q = q.filter((LogRecord.message.like(like)) | (LogRecord.context.like(like)) | (LogRecord.actor_email.like(like)))
    return q.order_by(LogRecord.created_at.desc()).limit(min(max(limit, 1), 200)).all()

