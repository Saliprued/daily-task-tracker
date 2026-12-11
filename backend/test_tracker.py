import pytest
from fastapi.testclient import TestClient

import main
from schema import TaskCreate


@pytest.fixture
def planner(tmp_path, monkeypatch):
    # Give each test its own temporary database.
    test_db = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_PATH", test_db)
    monkeypatch.setenv("DB_PATH", test_db)

    # The original in-memory version also starts with an empty Day 1.
    if hasattr(main, "days"):
        monkeypatch.setattr(main, "days", [
            {"id": 1, "title": "Day 1", "tasks": []}
        ])

    with TestClient(main.app) as client:
        yield client


def test_adding_task_stores_title_and_topic(planner):
    task = TaskCreate(title="Read chapter 1", topic="English", minutes=20)
    main.add_task(1, task)

    saved_tasks = main.get_days()[0]["tasks"]
    assert len(saved_tasks) == 1
    assert saved_tasks[0]["title"] == "Read chapter 1"
    assert saved_tasks[0]["topic"] == "English"


def test_two_new_tasks_receive_different_ids(planner):
    main.add_task(1, TaskCreate(title="Read", topic="English", minutes=20))
    main.add_task(1, TaskCreate(title="Write", topic="English", minutes=10))

    tasks = main.get_days()[0]["tasks"]
    assert len(tasks) == 2
    assert tasks[0]["id"] != tasks[1]["id"]


def test_valid_post_returns_created_task(planner):
    payload = {
        "title": "Practice Python",
        "topic": "Coding",
        "minutes": 30,
        "priority": "High",
    }
    response = planner.post("/days/1/tasks", json=payload)

    assert response.status_code == 201
    day = response.json()[0]
    assert day["id"] == 1
    assert len(day["tasks"]) == 1

    task = day["tasks"][0]
    assert isinstance(task["id"], int)
    for field, expected in payload.items():
        assert task[field] == expected
    assert task["completed"] is False