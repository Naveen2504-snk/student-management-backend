from contextlib import asynccontextmanager
import sqlite3

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app.database import get_db, init_db
from app.schemas import StudentCreate, StudentResponse


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure the SQLite database table exists when the app starts."""
    init_db()
    yield


app = FastAPI(title="Student Management API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Simple health check endpoint."""
    return {"status": "ok"}


@app.get("/students", response_model=list[StudentResponse])
def list_students(db: sqlite3.Connection = Depends(get_db)) -> list[dict]:
    """Return all students ordered by ID."""
    rows = db.execute("SELECT id, name, email, age FROM students ORDER BY id ASC").fetchall()
    return [dict(row) for row in rows]


@app.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    student: StudentCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    """Add a new student to the database."""
    try:
        cursor = db.execute(
            "INSERT INTO students (name, email, age) VALUES (?, ?, ?)",
            (student.name, student.email, student.age),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A student with this email already exists.",
        ) from exc

    created = db.execute(
        "SELECT id, name, email, age FROM students WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return dict(created)


@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Delete a student by ID."""
    cursor = db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )
    return {"message": "Student deleted successfully"}
