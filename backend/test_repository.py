import sqlite3
import pytest
from database import initialize, list_days, transaction

@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    # Each test gets its own temporary database file.
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test-planner.db"))
    initialize()

def insert_task(title, topic="Study", minutes=15):
    # Add a task directly to SQLite and return its ID.
    with transaction(write=True) as db:
        cursor = db.execute(
            "INSERT INTO tasks (day_id, title, topic, minutes, priority) "
            "VALUES (?, ?, ?, ?, ?)",
            (1, title, topic, minutes, "Medium"),
        )
        return cursor.lastrowid

def test_task_survives_reinitialization():
    task_id = insert_task("Practice Python")

    initialize()
    tasks = list_days()[0]["tasks"]

    assert len(tasks) == 1
    assert tasks[0]["id"] == task_id
    assert tasks[0]["title"] == "Practice Python"

def test_database_rejects_blank_title():
    with pytest.raises(sqlite3.IntegrityError):
        insert_task("   ")

    assert list_days()[0]["tasks"] == []

def test_database_rejects_blank_topic():
    with pytest.raises(sqlite3.IntegrityError):
        insert_task("Read", topic="   ")

    assert list_days()[0]["tasks"] == []


def test_title_with_apostrophe_is_preserved():
    insert_task("Review tomorrow's notes")

    assert list_days()[0]["tasks"][0]["title"] == "Review tomorrow's notes"

def test_database_rejects_zero_minutes():
    with pytest.raises(sqlite3.IntegrityError):
        insert_task("Read", minutes=0)

    assert list_days()[0]["tasks"] == []
