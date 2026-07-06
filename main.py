from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI(title="Student Service")

# --- Database Setup ---
DB_FILE = "students.db"

def init_db():
    """Initializes the database and creates the table if it doesn't exist."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            )
        """)
        conn.commit()

# Run table creation on startup
init_db()

# --- Pydantic Models ---
class StudentCreate(BaseModel):
    name: str
    email: str

class StudentUpdate(BaseModel):
    name: str
    email: str

class StudentResponse(BaseModel):
    id: int
    name: str
    email: str

# --- API Endpoints (Version 1) ---

@app.post("/v1/students", response_model=StudentResponse, status_code=201)
def create_student(student: StudentCreate):
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO student (name, email) VALUES (?, ?)", 
                (student.name, student.email)
            )
            conn.commit()
            student_id = cursor.lastrowid
            
            return StudentResponse(id=student_id, name=student.name, email=student.email)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already registered")

@app.get("/v1/students", response_model=list[StudentResponse])
def get_all_students():
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row # Allows column access by name
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM student")
        rows = cursor.fetchall()
        
        return [StudentResponse(**dict(row)) for row in rows]

@app.get("/v1/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int):
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM student WHERE id = ?", (student_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Student not found")
            
        return StudentResponse(**dict(row))

@app.put("/v1/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student: StudentUpdate):
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            # Execute the update query
            cursor.execute(
                "UPDATE student SET name = ?, email = ? WHERE id = ?", 
                (student.name, student.email, student_id)
            )
            conn.commit()
            
            # If rowcount is 0, it means no student with that ID existed
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Student not found")
                
            return StudentResponse(id=student_id, name=student.name, email=student.email)
            
    except sqlite3.IntegrityError:
        # Catches the case where they try to update to an email that another student already uses
        raise HTTPException(status_code=400, detail="Email already registered")

@app.delete("/v1/students/{student_id}")
def delete_student(student_id: int):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM student WHERE id = ?", (student_id,))
        conn.commit()
        
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Student not found")
            
        return {"message": f"Student {student_id} deleted successfully"}