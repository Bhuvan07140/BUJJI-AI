from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QHBoxLayout, QVBoxLayout
)


class FloatingAssistant(QWidget):

    def __init__(self, main_window):

        super().__init__()

        self.main_window = main_window
        self.drag_position = None

        self.setWindowTitle("BUJJI Mini")

        self.setWindowFlags(
            Qt.WindowType.Tool |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setFixedSize(340, 84)

        container = QWidget(self)
        container.setObjectName("floating")

        container.setStyleSheet("""
            QWidget#floating {
                background: #171a23;
                border: 1px solid #343849;
                border-radius: 24px;
            }

            QLabel {
                color: #f1f5f9;
                background: transparent;
                font-family: Segoe UI;
            }

            QPushButton {
                background: #24283a;
                color: #c7d2fe;
                border: none;
                border-radius: 12px;
                padding: 10px;
            }

            QPushButton:hover {
                background: #373d58;
            }
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(container)

        layout = QHBoxLayout(container)
        layout.setContentsMargins(16, 10, 12, 10)

        orb = QLabel("●")

        orb.setStyleSheet("""
            color: #a5b4fc;
            font-size: 36px;
        """)

        layout.addWidget(orb)

        text = QVBoxLayout()

        brand = QLabel("bujji.")

        brand.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )

        status = QLabel("Personal intelligence")

        status.setStyleSheet(
            "color: #9299aa; font-size: 11px;"
        )

        text.addWidget(brand)
        text.addWidget(status)

        layout.addLayout(text, 1)

        expand = QPushButton("Open")
        expand.clicked.connect(self.restore_main)

        layout.addWidget(expand)

    def restore_main(self):

        self.hide()

        self.main_window.showNormal()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:

            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

            event.accept()

    def mouseMoveEvent(self, event):

        if (
            self.drag_position is not None
            and event.buttons() & Qt.MouseButton.LeftButton
        ):

            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )

            event.accept()

    def mouseReleaseEvent(self, event):

        self.drag_position = None
        event.accept()
