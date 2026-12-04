# Student Management Backend

Simple REST API built with **FastAPI** and **SQLite** for practising backend API testing with **Pytest** and CI/CD with **GitHub Actions**.

## Setup & Run Locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs will be available at `http://localhost:8000/docs`.

## Endpoints

- `GET /health` — Health check
- `GET /students` — View all students
- `POST /students` — Add a student (`name`, `email`, `age`)
- `DELETE /students/{student_id}` — Delete a student by ID

## Running Tests

```bash
pytest -v
```

## Git Hooks (`pre-commit` & `pre-push`)

After `git init`, enable the hooks once:

```bash
pre-commit install
```

- **pre-commit:** Checks Python syntax (`compileall`)
- **pre-push:** Runs `pytest -v` before pushing


