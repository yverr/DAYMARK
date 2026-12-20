from app.config import DB_PATH
from core.task_service import TaskService
from database.connection import connect, initialize
from database.repositories import TaskRepository


def create_task_service():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = connect(DB_PATH)
    initialize(conn)
    return TaskService(TaskRepository(conn))