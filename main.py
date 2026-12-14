# Главный файл приложения
from fastapi import FastAPI, HTTPException, Query
from typing import List, Dict, Any
from datetime import datetime

app = FastAPI(
    title="ToDo лист API",
    description="API для управления задачами с использованием матрицы Эйзенхауэра",
    version="1.0.0",
    contact={"name": "Макоев Амир Заурбекович"},
)

# Временное хранилище (позже будет заменено на PostgreSQL)
tasks_db: List[Dict[str, Any]] = [
    {
        "id": 1,
        "title": "Сдать проект по FastAPI",
        "description": "Завершить разработку API и написать документацию",
        "is_important": True,
        "is_urgent": True,
        "quadrant": "Q1",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 2,
        "title": "Изучить SQLAlchemy",
        "description": "Прочитать документацию и попробовать примеры",
        "is_important": True,
        "is_urgent": False,
        "quadrant": "Q2",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 3,
        "title": "Сходить на лекцию",
        "description": None,
        "is_important": False,
        "is_urgent": True,
        "quadrant": "Q3",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 4,
        "title": "Посмотреть сериал",
        "description": "Новый сезон любимого сериала",
        "is_important": False,
        "is_urgent": False,
        "quadrant": "Q4",
        "completed": True,
        "created_at": datetime.now()
    },
]


@app.get("/")
async def root() -> dict:
    """Информация о приложении и его авторе."""
    return {
        "title": app.title,
        "description": app.description,
        "version": app.version,
        "contact": app.contact,
    }


@app.get("/tasks")
async def get_all_tasks() -> dict:
    return {"count": len(tasks_db), "tasks": tasks_db}


# Конкретные пути должны идти перед /tasks/{task_id}.
@app.get("/tasks/stats")
async def get_tasks_stats() -> dict:
    """Один проход по списку: O(n) времени, O(1) дополнительной памяти."""
    by_quadrant = {quadrant: 0 for quadrant in ("Q1", "Q2", "Q3", "Q4")}
    by_status = {"completed": 0, "pending": 0}
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        status = "completed" if task["completed"] else "pending"
        by_status[status] += 1
    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }


@app.get("/tasks/search")
async def search_tasks(q: str = Query(..., min_length=2)) -> dict:
    """Поиск без учёта регистра, включая задачи с description=None."""
    keyword = q.strip()
    if len(keyword) < 2:
        raise HTTPException(422, "Поисковый запрос должен содержать минимум 2 символа")
    matches = [
        task for task in tasks_db
        if keyword.casefold() in task["title"].casefold()
        or keyword.casefold() in (task["description"] or "").casefold()
    ]
    if not matches:
        raise HTTPException(404, "Задачи по запросу не найдены")
    return {"query": q, "count": len(matches), "tasks": matches}


@app.get("/tasks/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in ("Q1", "Q2", "Q3", "Q4"):
        raise HTTPException(400, "Неверный квадрант. Используйте: Q1, Q2, Q3, Q4")
    matches = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(matches), "tasks": matches}


@app.get("/tasks/status/{status}")
async def get_tasks_by_status(status: str) -> dict:
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Статус не найден. Используйте: completed, pending")
    matches = [task for task in tasks_db if task["completed"] == (status == "completed")]
    return {"status": status, "count": len(matches), "tasks": matches}


@app.get("/tasks/{task_id}")
async def get_task_by_id(task_id: int) -> dict:
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(404, "Задача не найдена")
