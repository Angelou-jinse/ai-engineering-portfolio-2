from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="Task Tracker API",
    description="A small demonstration API showing reliable validation and error handling.",
    version="1.0.0",
)

TaskStatus = Literal["todo", "in_progress", "done"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    task_status: TaskStatus | None = None


class Task(BaseModel):
    id: UUID
    title: str
    description: str
    task_status: TaskStatus
    created_at: datetime


# In-memory storage keeps this portfolio example easy to run.
# Data resets whenever the application restarts.
tasks: dict[UUID, Task] = {}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate):
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Task title cannot contain only whitespace.",
        )

    task = Task(
        id=uuid4(),
        title=clean_title,
        description=payload.description.strip(),
        task_status="todo",
        created_at=datetime.now(timezone.utc),
    )
    tasks[task.id] = task
    return task


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    # Explicitly clamp page size through validation and return a stable slice.
    ordered = sorted(tasks.values(), key=lambda item: item.created_at)
    return ordered[offset : offset + limit]


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: UUID):
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: UUID, payload: TaskUpdate):
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")

    changes = payload.model_dump(exclude_unset=True)
    if "title" in changes and changes["title"] is not None:
        clean_title = changes["title"].strip()
        if not clean_title:
            raise HTTPException(
                status_code=422,
                detail="Task title cannot contain only whitespace.",
            )
        changes["title"] = clean_title

    if "description" in changes and changes["description"] is not None:
        changes["description"] = changes["description"].strip()

    updated = task.model_copy(update=changes)
    tasks[task_id] = updated
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: UUID):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found.")
    del tasks[task_id]
    return None
