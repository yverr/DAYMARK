from datetime import datetime

from core.errors import NotFoundError, ValidationError
from core.models import Priority, Task, TaskStatus

MAX_TITLE_LENGTH = 100


def _sort_key(task):
    return (
        task.status != TaskStatus.PENDING,   # pending tasks first
        task.deadline is None,               # tasks with deadlines before those without
        task.deadline or datetime.max,       # earliest deadline first
        -task.priority,                      # higher priority first
    )


class TaskService:
    def __init__(self, repo, now=datetime.now):
        self.repo = repo
        self.now = now

    def create_task(self, title, description="", priority=Priority.MEDIUM, deadline=None):
        title = self._clean_title(title)

        try:
            priority = Priority(priority)
        except ValueError:
            raise ValidationError("Priority must be 1 (low), 2 (medium) or 3 (high).")

        if deadline is not None and deadline < self.now():
            raise ValidationError("Deadline cannot be in the past.")

        task = Task(
            title=title,
            description=description.strip(),
            priority=priority,
            deadline=deadline,
            created_at=self.now(),
        )
        return self.repo.add(task)

    def get_task(self, task_id):
        task = self.repo.get(task_id)
        if task is None:
            raise NotFoundError(f"Task {task_id} does not exist.")
        return task

    def list_tasks(self):
        return sorted(self.repo.list_all(), key=_sort_key)

    def update_task(self, task):
        task.title = self._clean_title(task.title)
        task.description = task.description.strip()
        if not self.repo.update(task):
            raise NotFoundError(f"Task {task.id} does not exist.")
        return task

    def complete_task(self, task_id):
        task = self.get_task(task_id)
        task.status = TaskStatus.COMPLETED
        self.repo.update(task)
        return task

    def delete_task(self, task_id):
        if not self.repo.delete(task_id):
            raise NotFoundError(f"Task {task_id} does not exist.")

    def _clean_title(self, title):
        title = (title or "").strip()
        if not title:
            raise ValidationError("Title cannot be empty.")
        if len(title) > MAX_TITLE_LENGTH:
            raise ValidationError(f"Title must be at most {MAX_TITLE_LENGTH} characters.")
        return title