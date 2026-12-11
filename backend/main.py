import logging
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import database
from schema import TaskCreate, TaskUpdate

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.initialize()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(sqlite3.OperationalError)
async def handle_database_error(request, exc):
    logger.error("Planner database operation failed", exc_info=exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "The planner database is unavailable. Please try again."},
    )


@app.get("/days")
def get_days():
    return database.list_days()


@app.post("/days", status_code=201)
def add_day():
    try:
        return database.create_days()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.delete("/days/{day_id}")
def delete_day(day_id: int):
    try:
        return database.delete_day(day_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/days/{day_id}/tasks", status_code=201)
def add_task(day_id: int, data: TaskCreate):
    title = data.title.strip()
    topic = data.topic.strip()

    if not title:
        raise HTTPException(status_code=400, detail="Enter a task title")
    if not topic:
        raise HTTPException(status_code=400, detail="Enter a task topic")

    try:
        return database.create_task(day_id, title, topic, data.minutes, data.priority)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.patch("/days/{day_id}/tasks/{task_id}")
def update_task(day_id: int, task_id: int, data: TaskUpdate):
    try:
        return database.update_task(day_id, task_id, data.minutes, data.completed)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.delete("/days/{day_id}/tasks/{task_id}")
def delete_task(day_id: int, task_id: int):
    try:
        return database.delete_task(day_id, task_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc