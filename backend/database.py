import os
import sqlite3
from pathlib import Path
from contextlib import closing, contextmanager


def connect():
    # Determine the database path from environment variables or use a default.
    path = Path(
        os.getenv("DB_PATH")
        or os.getenv("DATABASE_PATH")
        or "data/planner.db"
    )
    path.parent.mkdir(parents=True, exist_ok=True)

    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db

@contextmanager
def transaction(write=False):
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db

def initialize():
    # Read the schema.sql file and execute its statements to create the database schema.
    schema_file = Path(__file__).with_name("schema.sql")
    sql = schema_file.read_text(encoding="utf-8")

    with transaction(write=True) as db:
        existing = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'days'"
        ).fetchone()

        # Create the tables and the initial day in a single transaction.
        for statement in sql.split(";"):
            if statement.strip():
                db.execute(statement)

        if existing is None:
            db.execute("INSERT INTO days (id) VALUES (1)")

def planner(db):
    days = []

    for day in db.execute("SELECT id FROM days ORDER BY id"):
        day_id = day["id"]
        tasks = []

        rows = db.execute(
            "SELECT id, title, topic, minutes, priority, completed "
            "FROM tasks WHERE day_id = ? ORDER BY id",
            (day_id,),
        )

        for row in rows:
            task = dict(row)
            task["completed"] = bool(task["completed"])
            tasks.append(task)

        days.append({
            "id": day_id,
            "title": f"Day {day_id}",
            "tasks": tasks,
        })

    return days


def list_days():
    with transaction() as db:
        return planner(db)

def create_days():
    # Create a new day with the next available ID, up to 7 days.
    with transaction(write=True) as db:
        used_ids = [row["id"] for row in db.execute("SELECT id FROM days")]

        for day_id in range(1, 8):
            if day_id not in used_ids:
                db.execute("INSERT INTO days (id) VALUES (?)", (day_id,))
                return planner(db)

        raise ValueError("The week is full")

def create_task(day_id, title, topic, minutes, priority):
    with transaction(write=True) as db:
        day = db.execute(
            "SELECT id FROM days WHERE id = ?",
            (day_id,),
        ).fetchone()

        if day is None:
            raise ValueError("Day not found")

        db.execute(
            """
            INSERT INTO tasks (day_id, title, topic, minutes, priority)
            VALUES (?, ?, ?, ?, ?)
            """,
            (day_id, title, topic, minutes, priority),
        )

        return planner(db)

def delete_day(day_id):
    with transaction(write=True) as db:
        result = db.execute("DELETE FROM days WHERE id = ?", (day_id,))
        if result.rowcount == 0:
            raise ValueError("Day not found")
        return planner(db)

def update_task(day_id, task_id, minutes, completed):
    with transaction(write=True) as db:
        result = db.execute(
            """
            UPDATE tasks
            SET minutes = COALESCE(?, minutes),
                completed = COALESCE(?, completed)
            WHERE day_id = ? AND id = ?
            """,
            (minutes, completed, day_id, task_id),
        )
        if result.rowcount == 0:
            raise ValueError("Task not found")
        return planner(db)

def delete_task(day_id, task_id):
    with transaction(write=True) as db:
        result = db.execute(
            "DELETE FROM tasks WHERE day_id = ? AND id = ?",
            (day_id, task_id),
        )
        if result.rowcount == 0:
            raise ValueError("Task not found")
        return planner(db)


