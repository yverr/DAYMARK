import sys

from PySide6.QtWidgets import QApplication

from app.bootstrap import create_task_service
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    task_service = create_task_service()
    window = MainWindow(task_service)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()