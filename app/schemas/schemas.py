from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.db.models.models import TaskStatus


class TaskCreateResponse(BaseModel):
    id: int
    file_name: str
    status: TaskStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskResponse(BaseModel):
    id: int
    file_name: str
    status: TaskStatus
    extracted_data: dict | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
