from PySide6.QtCore import QDateTime
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QVBoxLayout,
)

from core.errors import NotFoundError, ValidationError
from core.models import Priority, TaskStatus


class TaskDialog(QDialog):
    def __init__(self, task, task_service, parent=None):
        super().__init__(parent)
        self.task = task
        self.service = task_service

        self.setWindowTitle("Edit task")
        self.resize(420, 320)

        self.title_input = QLineEdit(task.title)
        self.description_input = QPlainTextEdit(task.description)

        self.priority_input = QComboBox()
        for priority in Priority:
            self.priority_input.addItem(priority.name.title(), int(priority))
        self.priority_input.setCurrentIndex(
            self.priority_input.findData(int(task.priority))
        )

        self.deadline_check = QCheckBox("Has deadline")
        self.deadline_check.setChecked(task.deadline is not None)
        start = QDateTime(task.deadline) if task.deadline else QDateTime.currentDateTime().addDays(1)
        self.deadline_input = QDateTimeEdit(start)
        self.deadline_input.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setEnabled(task.deadline is not None)
        self.deadline_check.toggled.connect(self.deadline_input.setEnabled)

        self.completed_check = QCheckBox("Completed")
        self.completed_check.setChecked(task.status == TaskStatus.COMPLETED)

        form = QFormLayout()
        form.addRow("Title", self.title_input)
        form.addRow("Description", self.description_input)
        form.addRow("Priority", self.priority_input)
        form.addRow(self.deadline_check, self.deadline_input)
        form.addRow("", self.completed_check)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def accept(self):
        # Copy the form values onto the task, then let the service validate and save.
        self.task.title = self.title_input.text()
        self.task.description = self.description_input.toPlainText()
        self.task.priority = Priority(self.priority_input.currentData())
        self.task.status = (
            TaskStatus.COMPLETED if self.completed_check.isChecked() else TaskStatus.PENDING
        )
        if self.deadline_check.isChecked():
            deadline = self.deadline_input.dateTime().toPython()
            self.task.deadline = deadline.replace(second=0, microsecond=0)
        else:
            self.task.deadline = None

        try:
            self.service.update_task(self.task)
        except (ValidationError, NotFoundError) as error:
            QMessageBox.warning(self, "Cannot save task", str(error))
            return  # stay open so the user can fix it

        super().accept()