from PySide6.QtCore import QThread, Signal, QTimer
from PySide6.QtWidgets import (
    QDialog, QLabel, QVBoxLayout,
    QHBoxLayout, QPushButton,
    QLineEdit, QPlainTextEdit,
    QProgressBar
)

from intelligence.task_planner import TaskPlanner
from intelligence.dependency_engine import DependencyEngine
from intelligence.confirmation_engine import ConfirmationEngine
from intelligence.sequential_executor import SequentialExecutor
from intelligence.windows_execution import WindowsExecutionAdapter


class AgentWorker(QThread):

    completed = Signal(object)
    failed = Signal(str)
    progress = Signal(int, str)

    def __init__(self, plan, parent=None):

        super().__init__(parent)

        self.plan = plan
        self.count = 0

    def run(self):

        try:

            adapter = WindowsExecutionAdapter()

            def execute_task(command, intent):

                self.progress.emit(
                    self.count,
                    "Executing: " + command
                )

                result = adapter.execute(
                    command, intent
                )

                if result.get("status") == "verified":
                    self.count += 1

                self.progress.emit(
                    self.count,
                    command + " | " +
                    result.get("status", "uncertain")
                )

                return result

            executor = SequentialExecutor(
                execute_task
            )

            result = executor.execute(self.plan)

            result["report"] = executor.report(result)

            self.completed.emit(result)

        except Exception as error:

            self.failed.emit(str(error))


class AgentPanel(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("BUJJI | Agent Intelligence")
        self.resize(640, 560)

        self.planner = TaskPlanner()
        self.dependencies = DependencyEngine()
        self.confirmation = ConfirmationEngine()

        self.worker = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Bujji Agent")

        title.setStyleSheet(
            "font-size: 28px; font-weight: bold;"
        )

        layout.addWidget(title)

        subtitle = QLabel(
            "Plan, approve and execute multiple tasks."
        )

        subtitle.setStyleSheet("color: #9299aa;")

        layout.addWidget(subtitle)

        self.request = QLineEdit()

        self.request.setPlaceholderText(
            "Open Calculator and check my battery"
        )

        layout.addWidget(self.request)

        self.plan_button = QPushButton("Create plan")
        self.plan_button.clicked.connect(self.create_plan)

        layout.addWidget(self.plan_button)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(500)

        layout.addWidget(self.output, 1)

        self.status = QLabel("Ready")

        self.status.setStyleSheet("color: #a5b4fc;")

        layout.addWidget(self.status)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)

        self.progress.setStyleSheet("""
            QProgressBar {
                background: #292d3a;
                border: none;
                border-radius: 5px;
                min-height: 10px;
                text-align: center;
            }

            QProgressBar::chunk {
                background: #818cf8;
                border-radius: 5px;
            }
        """)

        layout.addWidget(self.progress)

        controls = QHBoxLayout()

        self.approve_button = QPushButton(
            "Approve and execute"
        )

        self.approve_button.setEnabled(False)

        self.approve_button.clicked.connect(
            self.approve
        )

        self.cancel_button = QPushButton("Cancel plan")
        self.cancel_button.setEnabled(False)

        self.cancel_button.clicked.connect(
            self.cancel
        )

        controls.addWidget(self.cancel_button)
        controls.addWidget(self.approve_button)

        layout.addLayout(controls)

        self.request.textChanged.connect(
            self.invalidate_plan
        )

        self.expiry_timer = QTimer(self)
        self.expiry_timer.setSingleShot(True)
        self.expiry_timer.timeout.connect(
            self.expire_plan
        )

    def invalidate_plan(self, *args):

        if self.worker is None:

            self.confirmation.clear()
            self.expiry_timer.stop()
            self.approve_button.setEnabled(False)
            self.cancel_button.setEnabled(False)
            self.status.setText("Create a new plan.")

    def create_plan(self):

        if self.worker is not None:
            return

        self.confirmation.clear()
        self.expiry_timer.stop()

        self.approve_button.setEnabled(False)
        self.cancel_button.setEnabled(False)

        try:

            plan = self.dependencies.prepare(
                self.planner.create_plan(
                    self.request.text()
                )
            )

            self.output.setPlainText(
                self.planner.preview(plan)
            )

            if not plan.get("success"):

                self.status.setText("Plan unavailable.")
                return

            self.confirmation.request(plan)

            self.progress.setRange(
                0, len(plan["tasks"])
            )

            self.progress.setValue(0)

            self.approve_button.setEnabled(True)
            self.cancel_button.setEnabled(True)

            self.status.setText(
                "Waiting for your approval."
            )

            self.expiry_timer.start(60000)

        except Exception as error:

            self.output.setPlainText(str(error))
            self.status.setText("Planning failed.")

    def expire_plan(self):

        self.confirmation.clear()

        self.approve_button.setEnabled(False)
        self.cancel_button.setEnabled(False)

        self.status.setText(
            "Approval expired. Create a new plan."
        )

    def cancel(self):

        self.confirmation.clear()
        self.expiry_timer.stop()

        self.approve_button.setEnabled(False)
        self.cancel_button.setEnabled(False)

        self.status.setText("Plan cancelled.")

    def approve(self):

        if self.worker is not None:
            return

        approval = self.confirmation.handle(
            "proceed"
        )

        self.expiry_timer.stop()

        if approval.get("status") != "approved":

            self.expire_plan()
            return

        self.approve_button.setEnabled(False)
        self.cancel_button.setEnabled(False)
        self.plan_button.setEnabled(False)
        self.request.setEnabled(False)

        self.worker = AgentWorker(
            approval["plan"], self
        )

        self.worker.progress.connect(
            self.update_progress
        )

        self.worker.completed.connect(
            self.show_result
        )

        self.worker.failed.connect(
            self.show_error
        )

        self.worker.finished.connect(
            self.cleanup
        )

        self.worker.finished.connect(
            self.worker.deleteLater
        )

        self.worker.start()

    def update_progress(self, count, message):

        self.progress.setValue(count)
        self.status.setText(message)
        self.output.appendPlainText(message)

    def show_result(self, result):

        self.output.appendPlainText(
            "\n" + result["report"]
        )

        for recovery in result.get(
            "recoveries", []
        ):

            self.output.appendPlainText(
                "\nRecovery: " +
                recovery["suggestion"]
            )

        self.status.setText(
            "Completed successfully."
            if result.get("success")
            else "Execution stopped. Review results."
        )

    def show_error(self, error):

        self.output.appendPlainText(
            "\nError: " + error
        )

        self.status.setText("Execution failed.")

    def cleanup(self):

        self.worker = None
        self.request.setEnabled(True)
        self.plan_button.setEnabled(True)

    def closeEvent(self, event):

        if self.worker is not None:

            event.ignore()

            self.status.setText(
                "Please wait for execution to finish."
            )

            return

        self.confirmation.clear()
        self.expiry_timer.stop()

        super().closeEvent(event)

    def reject(self):

        if self.worker is None:

            self.confirmation.clear()
            self.expiry_timer.stop()

            super().reject()
