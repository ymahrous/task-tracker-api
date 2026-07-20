import logging
import database
from typing import Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from models import TaskCreate, TaskUpdate
from fastapi import FastAPI, HTTPException, Depends

# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# --- FastAPI App ---
app = FastAPI()

@app.on_event("startup")
def startup():
    logger.info("Starting up application...")
    database.init_db()

# --- API Routes ---
@app.get("/tasks")
def get_tasks(search: Optional[str] = None, done: Optional[bool] = None, db: Session = Depends(database.get_db)):
    if search is not None:
        logger.info(f"GET /tasks - Search: '{search}', Done: {done}")
    if done is not None:
        logger.info(f"GET /tasks - Done: {done}")
    return database.get_all_tasks(db, search=search, done=done)

@app.get("/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(database.get_db)):
    logger.info(f"GET /tasks/{task_id}")
    task = database.get_task_by_id(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(database.get_db)):
    logger.info(f"POST /tasks - Title: '{task.title}'")
    if not task.title.strip():
        logger.warning("Attempted to create task with empty title")
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    return database.create_task_in_db(db, title=task.title, done=task.done)

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(database.get_db)):
    logger.info(f"PUT /tasks/{task_id}")
    existing_task = database.get_task_by_id(db, task_id)
    if not existing_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Merge existing data with new data
    new_title = task_update.title if task_update.title is not None else existing_task['title']
    new_done = task_update.done if task_update.done is not None else existing_task['done']
    
    return database.update_task_in_db(db, task_id=task_id, title=new_title, done=new_done)

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(database.get_db)):
    logger.info(f"DELETE /tasks/{task_id}")
    was_deleted = database.delete_task_from_db(db, task_id)
    if not was_deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    return None