from PySide6.QtWidgets import QMainWindow, QLabel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Daymark")
        self.resize(900, 600)

        placeholder = QLabel("Daymark is running.")
        self.setCentralWidget(placeholder)