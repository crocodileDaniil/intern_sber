from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.utils.auth import Role, require_roles
from app.db.database import Base, SessionLocal, engine, get_db
from app.db.models.models import CPTask
from app.schemas.schemas import TaskCreateResponse, TaskResponse
from app.services.tasks import process_task


app = FastAPI(
    title="Commercial Offers",
    description="API for async processing of commercial offer archives.",
    version="1.0.0",
)


@app.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(bind=engine)


@app.post(
    "/cp/tasks",
    response_model=TaskCreateResponse,
    status_code=201,
    dependencies=[Depends(require_roles(Role.admin, Role.specialist))],
)
async def create_cp_task(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> CPTask:
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only zip archives are supported")

    file_content = await file.read()
    task = CPTask(file_name=file.filename)
    db.add(task)
    db.commit()
    db.refresh(task)

    background_tasks.add_task(process_task, task.id, file_content, SessionLocal)
    return task


@app.get(
    "/cp/tasks/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(require_roles(Role.admin, Role.specialist, Role.user))],
)
def get_cp_task(task_id: int, db: Session = Depends(get_db)) -> CPTask:
    task = db.get(CPTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
