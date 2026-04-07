from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
import sqlite3
from fastapi.responses import JSONResponse

app = FastAPI(title="Todo API", description="A simple Todo API with CRUD operations")

# Pydantic model for Todo
class Todo(BaseModel):
    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    completed: bool = False

class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

# Database setup
def get_db_connection():
    conn = sqlite3.connect('todos.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Helper function to convert Row to Todo
def row_to_todo(row: sqlite3.Row) -> Todo:
    return Todo(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"])
    )

# GET all todos from database
@app.get("/todos", response_model=List[Todo])
def get_all_todos():
    """
    Get all todos from the database
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos")
    rows = cursor.fetchall()
    conn.close()
    
    todos = [row_to_todo(row) for row in rows]
    return todos

# GET todo by ID
@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo_by_id(todo_id: int):
    """
    Get a specific todo by its ID
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found"
        )
    
    return row_to_todo(row)

# POST Request (Create Todo)
@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):
    """
    Create a new todo
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
        (todo.title, todo.description, todo.completed)
    )
    conn.commit()
    todo_id = cursor.lastrowid
    conn.close()
    
    # Return the created todo with its ID
    return Todo(
        id=todo_id,
        title=todo.title,
        description=todo.description,
        completed=todo.completed
    )

# PUT Request (Update Todo)
@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo_update: TodoUpdate):
    """
    Update an existing todo
    """
    # First check if todo exists
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    existing_todo = cursor.fetchone()
    
    if existing_todo is None:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found"
        )
    
    # Update only the fields that are provided
    update_fields = []
    update_values = []
    
    if todo_update.title is not None:
        update_fields.append("title = ?")
        update_values.append(todo_update.title)
    
    if todo_update.description is not None:
        update_fields.append("description = ?")
        update_values.append(todo_update.description)
    
    if todo_update.completed is not None:
        update_fields.append("completed = ?")
        update_values.append(todo_update.completed)
    
    if not update_fields:
        conn.close()
        return row_to_todo(existing_todo)
    
    update_values.append(todo_id)
    update_query = f"UPDATE todos SET {', '.join(update_fields)} WHERE id = ?"
    
    cursor.execute(update_query, update_values)
    conn.commit()
    
    # Get the updated todo
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    updated_row = cursor.fetchone()
    conn.close()
    
    return row_to_todo(updated_row)

# DELETE Request (Delete Todo)
@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int):
    """
    Delete a todo by its ID
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if todo exists
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    existing_todo = cursor.fetchone()
    
    if existing_todo is None:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found"
        )
    
    # Delete the todo
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    
    return JSONResponse(
        status_code=status.HTTP_204_NO_CONTENT,
        content={"message": f"Todo with id {todo_id} deleted successfully"}
    )

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "Todo API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
