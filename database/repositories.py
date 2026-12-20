from datetime import datetime

from core.models import Priority, Task, TaskStatus


def _to_text(value):
    return value.isoformat() if value else None


def _row_to_task(row):
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        priority=Priority(row["priority"]),
        deadline=datetime.fromisoformat(row["deadline"]) if row["deadline"] else None,
        status=TaskStatus(row["status"]),
        created_at=datetime.fromisoformat(row["created_at"]),
    )


class TaskRepository:
    def __init__(self, conn):
        self.conn = conn

    def add(self, task):
        cur = self.conn.execute(
            "INSERT INTO tasks (title, description, priority, deadline, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                task.title,
                task.description,
                int(task.priority),
                _to_text(task.deadline),
                task.status.value,
                task.created_at.isoformat(),
            ),
        )
        self.conn.commit()
        task.id = cur.lastrowid
        return task

    def get(self, task_id):
        row = self.conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        return _row_to_task(row) if row else None

    def list_all(self):
        rows = self.conn.execute("SELECT * FROM tasks ORDER BY created_at").fetchall()
        return [_row_to_task(row) for row in rows]

    def update(self, task):
        cur = self.conn.execute(
            "UPDATE tasks SET title = ?, description = ?, priority = ?, "
            "deadline = ?, status = ? WHERE id = ?",
            (
                task.title,
                task.description,
                int(task.priority),
                _to_text(task.deadline),
                task.status.value,
                task.id,
            ),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def delete(self, task_id):
        cur = self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        return cur.rowcount > 0