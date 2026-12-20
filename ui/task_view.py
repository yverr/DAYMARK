from PySide6.QtCore import QDateTime, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.errors import NotFoundError, ValidationError
from core.models import Priority
from ui.task_dialog import TaskDialog


class TaskView(QWidget):
    COLUMNS = ["Title", "Priority", "Deadline", "Status"]

    def __init__(self, task_service):
        super().__init__()
        self.service = task_service
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        # --- add-task form ---
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("What do you need to do?")

        self.priority_input = QComboBox()
        for priority in Priority:
            self.priority_input.addItem(priority.name.title(), int(priority))
        self.priority_input.setCurrentIndex(1)  # Medium

        self.deadline_check = QCheckBox("Deadline")
        self.deadline_input = QDateTimeEdit(QDateTime.currentDateTime().addDays(1))
        self.deadline_input.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setEnabled(False)

        add_button = QPushButton("Add task")

        form = QHBoxLayout()
        form.addWidget(self.title_input, stretch=1)
        form.addWidget(self.priority_input)
        form.addWidget(self.deadline_check)
        form.addWidget(self.deadline_input)
        form.addWidget(add_button)

        # --- task table ---
        self.table = QTableWidget(0, len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)

        # --- action buttons ---
        complete_button = QPushButton("Mark completed")
        delete_button = QPushButton("Delete")

        actions = QHBoxLayout()
        actions.addStretch()
        actions.addWidget(complete_button)
        actions.addWidget(delete_button)

        # --- put it together ---
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.table)
        layout.addLayout(actions)

        # --- connect signals to handlers ---
        add_button.clicked.connect(self.add_task)
        self.title_input.returnPressed.connect(self.add_task)
        self.deadline_check.toggled.connect(self.deadline_input.setEnabled)
        complete_button.clicked.connect(self.complete_selected)
        delete_button.clicked.connect(self.delete_selected)
        self.table.doubleClicked.connect(self.edit_selected)

    # ---------- handlers ----------

    def add_task(self):
        deadline = None
        if self.deadline_check.isChecked():
            deadline = self.deadline_input.dateTime().toPython()
            deadline = deadline.replace(second=0, microsecond=0)

        try:
            self.service.create_task(
                title=self.title_input.text(),
                priority=self.priority_input.currentData(),
                deadline=deadline,
            )
        except ValidationError as error:
            QMessageBox.warning(self, "Cannot add task", str(error))
            return

        self.title_input.clear()
        self.refresh()

    def edit_selected(self):
        task_id = self._selected_task_id()
        if task_id is None:
            return

        try:
            task = self.service.get_task(task_id)
        except NotFoundError as error:
            QMessageBox.warning(self, "Task not found", str(error))
            self.refresh()
            return

        dialog = TaskDialog(task, self.service, self)
        dialog.exec()
        self.refresh()

    def complete_selected(self):
        task_id = self._selected_task_id()
        if task_id is None:
            return
        try:
            self.service.complete_task(task_id)
        except NotFoundError as error:
            QMessageBox.warning(self, "Task not found", str(error))
        self.refresh()

    def delete_selected(self):
        task_id = self._selected_task_id()
        if task_id is None:
            return

        answer = QMessageBox.question(self, "Delete task", "Delete this task permanently?")
        if answer != QMessageBox.Yes:
            return

        try:
            self.service.delete_task(task_id)
        except NotFoundError as error:
            QMessageBox.warning(self, "Task not found", str(error))
        self.refresh()

    # ---------- helpers ----------

    def refresh(self):
        tasks = self.service.list_tasks()
        self.table.setRowCount(len(tasks))

        for row, task in enumerate(tasks):
            deadline = task.deadline.strftime("%Y-%m-%d %H:%M") if task.deadline else "—"
            values = [task.title, task.priority.name.title(), deadline, task.status.value.title()]

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 0:
                    item.setData(Qt.UserRole, task.id)  # hidden id travels with the row
                self.table.setItem(row, column, item)

    def _selected_task_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return self.table.item(row, 0).data(Qt.UserRole)