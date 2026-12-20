from datetime import datetime

import pytest

from core.models import Priority, Task, TaskStatus
from database.repositories import TaskRepository


@pytest.fixture
def repo(conn):
    return TaskRepository(conn)


def test_add_assigns_an_id(repo):
    task = repo.add(Task("Study"))

    assert task.id is not None


def test_task_survives_a_round_trip(repo):
    original = Task(
        "Finish report",
        description="Chapters 1-3",
        priority=Priority.HIGH,
        deadline=datetime(2026, 12, 31, 17, 0),
    )
    repo.add(original)

    loaded = repo.get(original.id)

    assert loaded == original


def test_get_missing_task_returns_none(repo):
    assert repo.get(999) is None


def test_list_all_returns_every_task(repo):
    repo.add(Task("One"))
    repo.add(Task("Two"))

    titles = [task.title for task in repo.list_all()]

    assert titles == ["One", "Two"]


def test_update_changes_saved_task(repo):
    task = repo.add(Task("Draft"))
    task.title = "Final"
    task.status = TaskStatus.COMPLETED

    assert repo.update(task) is True

    loaded = repo.get(task.id)
    assert loaded.title == "Final"
    assert loaded.status == TaskStatus.COMPLETED


def test_update_missing_task_returns_false(repo):
    ghost = Task("Ghost", id=999)

    assert repo.update(ghost) is False


def test_delete_removes_task(repo):
    task = repo.add(Task("Temporary"))

    assert repo.delete(task.id) is True
    assert repo.get(task.id) is None


def test_delete_missing_task_returns_false(repo):
    assert repo.delete(999) is False