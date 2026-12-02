from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from database import init_db, get_db
from auth import router as auth_router, get_current_user
from models import (
    UserOut,
    TaskCreate,
    TaskUpdate,
    TaskOut
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="STEVEN TASK MANAGER",
    description="Multi-user Task Management API",
    version="2.0.0",
    lifespan=lifespan
)


# Authentication routes
app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Steven Task Manager API",
        "version": "2.0.0"
    }


# Current user
@app.get("/me", response_model=UserOut)
def get_profile(
    current_user=Depends(get_current_user)
):
    return current_user


# Convert database row
def task_to_dict(task):
    return {
        "id": task["id"],
        "title": task["title"],
        "done": bool(task["done"])
    }


# GET: List user's tasks
@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):

    tasks = db.execute(
        """
        SELECT id, title, done
        FROM tasks
        WHERE user_id = ?
        ORDER BY id
        """,
        (current_user["id"],)
    ).fetchall()

    return [task_to_dict(task) for task in tasks]


# POST: Create task
@app.post("/tasks", response_model=TaskOut, status_code=201)
def add_task(
    task: TaskCreate,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):

    cursor = db.execute(
        """
        INSERT INTO tasks (title, done, user_id)
        VALUES (?, ?, ?)
        """,
        (
            task.title,
            task.done,
            current_user["id"]
        )
    )

    db.commit()

    new_task = db.execute(
        """
        SELECT id, title, done
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (cursor.lastrowid, current_user["id"])
    ).fetchone()

    return task_to_dict(new_task)


# GET: Get one task
@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):

    task = db.execute(
        """
        SELECT id, title, done
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, current_user["id"])
    ).fetchone()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task_to_dict(task)


# PUT: Update task
@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    updated_task: TaskUpdate,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):

    cursor = db.execute(
        """
        UPDATE tasks
        SET title = ?, done = ?
        WHERE id = ? AND user_id = ?
        """,
        (
            updated_task.title,
            updated_task.done,
            task_id,
            current_user["id"]
        )
    )

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.commit()

    task = db.execute(
        """
        SELECT id, title, done
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, current_user["id"])
    ).fetchone()

    return task_to_dict(task)


# DELETE: Delete task
@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):

    task = db.execute(
        """
        SELECT id, title, done
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, current_user["id"])
    ).fetchone()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.execute(
        """
        DELETE FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, current_user["id"])
    )

    db.commit()

    return {
        "message": "Task deleted successfully",
        "deleted_task": task_to_dict(task)
    }
