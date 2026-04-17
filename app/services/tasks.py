from sqlalchemy.orm import Session

from app.db.models.models import CPTask, TaskStatus
from app.services.parser import ArchiveParseError, extract_commercial_offers


def process_task(task_id: int, file_content: bytes, db_factory) -> None:
    db: Session = db_factory()
    try:
        task = db.get(CPTask, task_id)
        if task is None:
            return

        task.status = TaskStatus.processing
        task.error = None
        db.commit()

        try:
            task.extracted_data = extract_commercial_offers(file_content)
            task.status = TaskStatus.completed
        except ArchiveParseError as exc:
            task.status = TaskStatus.failed
            task.error = str(exc)
        except Exception as exc:
            task.status = TaskStatus.failed
            task.error = f"Unexpected processing error: {exc}"
        finally:
            db.commit()
    finally:
        db.close()
