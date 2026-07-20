# app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

# Helper function to connect to the database
def get_db_connection():
    conn = sqlite3.connect('tasks.db')
    # This enables column access by name: row['column_name']
    conn.row_factory = sqlite3.Row
    return conn

# Startup event to initialize DB and seed data
@app.on_event("startup")
def startup():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create the table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done BOOLEAN NOT NULL DEFAULT 0
        )
    ''')
    
    # Check if the table is empty
    cursor.execute('SELECT COUNT(*) FROM tasks')
    count = cursor.fetchone()[0]
    
    # Insert example tasks only if the table is empty
    if count == 0:
        cursor.execute('INSERT INTO tasks (title, done) VALUES (?, ?)', ('Buy groceries', 0))
        cursor.execute('INSERT INTO tasks (title, done) VALUES (?, ?)', ('Read a book', 1))
        cursor.execute('INSERT INTO tasks (title, done) VALUES (?, ?)', ('Walk the dog', 0))
    
    conn.commit()
    conn.close()

# Pydantic model for input validation
class TaskCreate(BaseModel):
    title: str
    done: bool = False

class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None

@app.get("/tasks")
def get_tasks(search: Optional[str] = None, done: Optional[bool] = None):
    conn = get_db_connection()
    
    query = 'SELECT * FROM tasks WHERE 1=1' # 1=1 makes it easy to append AND conditions
    params = []
    
    if search:
        query += ' AND title LIKE ?'
        params.append(f'%{search}%')
        
    if done is not None:
        # SQLite uses 1/0 for booleans
        query += ' AND done = ?'
        params.append(1 if done else 0)
        
    tasks = conn.execute(query, params).fetchall()
    conn.close()
    
    return [dict(task) for task in tasks]

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    conn = get_db_connection()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()
    
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
        
    return dict(task)

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    if not task.title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO tasks (title, done) VALUES (?, ?)', (task.title, task.done))
    conn.commit()
    
    # Get the ID of the newly inserted row
    new_task_id = cursor.lastrowid
    
    # Fetch the newly created task to return it
    new_task = conn.execute('SELECT * FROM tasks WHERE id = ?', (new_task_id,)).fetchone()
    conn.close()
    
    return dict(new_task)

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task_update: TaskUpdate):
    conn = get_db_connection()
    
    # Check if task exists
    existing_task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    if existing_task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Merge existing data with new data
    existing_task = dict(existing_task)
    new_title = task_update.title if task_update.title is not None else existing_task['title']
    new_done = task_update.done if task_update.done is not None else existing_task['done']
    
    # Update the database
    conn.execute('UPDATE tasks SET title = ?, done = ? WHERE id = ?', (new_title, new_done, task_id))
    conn.commit()
    
    # Fetch updated task to return
    updated_task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()
    
    return dict(updated_task)

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    conn = get_db_connection()
    
    # Check if task exists
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    if task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
        
    conn.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    
    return None # 204 No Content