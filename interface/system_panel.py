from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QDialog, QLabel, QVBoxLayout,
    QPushButton, QProgressBar
)

from proactive.system_monitor import SystemMonitor


class SystemWorker(QObject):

    completed = Signal(object)
    failed = Signal(str)
    finished = Signal()

    @Slot()
    def run(self):

        try:

            monitor = SystemMonitor()

            self.completed.emit(
                monitor.snapshot()
            )

        except Exception as error:

            self.failed.emit(str(error))

        finally:

            self.finished.emit()


class SystemPanel(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("BUJJI | System")
        self.resize(400, 420)

        self.thread = None
        self.worker = None
        self.metrics = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("System overview")

        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        layout.addWidget(title)

        self.status = QLabel("Ready")
        layout.addWidget(self.status)

        for name in [
            "CPU", "RAM", "Battery", "Storage"
        ]:

            label = QLabel(name + " | --")

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)

            bar.setStyleSheet("""
                QProgressBar {
                    background: #242838;
                    border: none;
                    border-radius: 4px;
                    min-height: 8px;
                }

                QProgressBar::chunk {
                    background: #818cf8;
                    border-radius: 4px;
                }
            """)

            layout.addWidget(label)
            layout.addWidget(bar)

            self.metrics[name] = (label, bar)

        layout.addStretch()

        self.refresh_button = QPushButton("Refresh")

        self.refresh_button.clicked.connect(
            self.refresh
        )

        layout.addWidget(self.refresh_button)

    def refresh(self):

        if self.thread is not None:
            return

        self.refresh_button.setEnabled(False)
        self.status.setText("Reading system information...")

        self.thread = QThread(self)
        self.worker = SystemWorker()

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)

        self.worker.completed.connect(self.show_data)
        self.worker.failed.connect(self.show_error)

        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)

        self.thread.finished.connect(self.cleanup)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def update_metric(self, name, value, details=""):

        label, bar = self.metrics[name]

        label.setText(
            f"{name} | {value:.0f}% {details}"
        )

        bar.setValue(int(value))

    def show_data(self, data):

        self.update_metric(
            "CPU", data["cpu"]["usage"]
        )

        self.update_metric(
            "RAM", data["ram"]["usage"]
        )

        self.update_metric(
            "Storage",
            data["disk"]["usage"],
            f"| {data['disk']['free_gb']:.1f} GB free"
        )

        battery = data.get("battery")

        if battery:

            self.update_metric(
                "Battery",
                battery["percent"],
                "| Plugged in" if battery["plugged"]
                else "| Unplugged"
            )

        else:

            self.metrics["Battery"][0].setText(
                "Battery | Unavailable"
            )

        self.status.setText("System information updated")

    def show_error(self, error):

        self.status.setText(
            "System information unavailable"
        )

        print("[SYSTEM PANEL ERROR]", error)

    def cleanup(self):

        self.thread = None
        self.worker = None

        self.refresh_button.setEnabled(True)

    def closeEvent(self, event):

        if self.thread is not None:
            event.ignore()
            return

        super().closeEvent(event)

    def reject(self):

        if self.thread is None:
            super().reject()
