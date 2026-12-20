from core.models import Priority, Task, TaskStatus


def test_new_task_has_sensible_defaults():
    task = Task("Study")

    assert task.title == "Study"
    assert task.priority == Priority.MEDIUM
    assert task.status == TaskStatus.PENDING
    assert task.deadline is None
    assert task.id is None


def test_priorities_can_be_compared():
    assert Priority.HIGH > Priority.LOW