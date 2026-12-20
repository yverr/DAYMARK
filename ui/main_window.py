from PySide6.QtWidgets import QMainWindow

from ui.task_view import TaskView


class MainWindow(QMainWindow):
    def __init__(self, task_service):
        super().__init__()

        self.setWindowTitle("Daymark")
        self.resize(900, 600)

        self.setCentralWidget(TaskView(task_service))