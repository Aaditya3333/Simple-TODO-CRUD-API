# Todo API Project

A FastAPI-based Todo application with full CRUD operations.

## Setup

1. Create and activate virtual environment:
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python main.py
   # or
   uvicorn main:app --reload
   ```

## API Endpoints

- `GET /todos` - Get all todos
- `GET /todos/{id}` - Get todo by ID
- `POST /todos` - Create new todo
- `PUT /todos/{id}` - Update todo
- `DELETE /todos/{id}` - Delete todo
- `GET /health` - Health check

## Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.
