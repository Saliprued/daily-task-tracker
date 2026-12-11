from fastapi.testclient import TestClient

from main import app


def test_spaces_only_title_does_not_add_task(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "planner.db"))

    with TestClient(app) as client:
        day = client.get("/days").json()[0]
        day_id = day["id"]
        count_before = len(day["tasks"])

        response = client.post(
            f"/days/{day_id}/tasks",
            json={
                "title": "   ",
                "topic": "Study",
                "minutes": 30,
                "priority": "High",
            },
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Enter a task title"

        days = client.get("/days").json()
        updated_day = next(day for day in days if day["id"] == day_id)
        assert len(updated_day["tasks"]) == count_before