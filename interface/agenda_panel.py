from datetime import datetime

from PySide6.QtWidgets import (
    QDialog, QLabel, QVBoxLayout,
    QHBoxLayout, QPushButton,
    QListWidget, QListWidgetItem
)

from proactive.reminder_engine import ReminderEngine
from proactive.schedule_engine import ScheduleEngine


class AgendaPanel(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("BUJJI | Your Agenda")
        self.resize(520, 500)

        self.reminders = ReminderEngine()
        self.schedules = ScheduleEngine()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Your agenda")

        title.setStyleSheet(
            "font-size: 26px; font-weight: bold;"
        )

        layout.addWidget(title)

        self.summary = QLabel("Loading agenda...")

        self.summary.setStyleSheet(
            "color: #a5b4fc;"
        )

        layout.addWidget(self.summary)

        layout.addWidget(QLabel("PENDING REMINDERS"))

        self.reminder_list = QListWidget()
        layout.addWidget(self.reminder_list, 1)

        layout.addWidget(QLabel("RECURRING SCHEDULES"))

        self.schedule_list = QListWidget()
        layout.addWidget(self.schedule_list, 1)

        for widget in [
            self.reminder_list,
            self.schedule_list
        ]:

            widget.setStyleSheet("""
                QListWidget {
                    background: #151821;
                    border: 1px solid #292d3a;
                    border-radius: 12px;
                    padding: 8px;
                    color: #e8eaf0;
                }

                QListWidget::item {
                    padding: 12px;
                    border-bottom: 1px solid #242833;
                }

                QListWidget::item:selected {
                    background: #292d40;
                    color: #c7d2fe;
                }
            """)

        controls = QHBoxLayout()

        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh)

        close = QPushButton("Close")
        close.clicked.connect(self.close)

        controls.addWidget(refresh)
        controls.addWidget(close)

        layout.addLayout(controls)

        self.refresh()

    def format_time(self, timestamp):

        return datetime.fromtimestamp(
            timestamp
        ).strftime("%d %b, %I:%M %p")

    def refresh(self):

        self.reminder_list.clear()
        self.schedule_list.clear()

        try:

            reminders = self.reminders.pending()
            schedules = self.schedules.list_tasks()

            self.summary.setText(
                f"{len(reminders)} pending reminders"
                f"  |  {len(schedules)} schedules"
            )

            for record in reminders:

                due = self.format_time(
                    record["due_at"]
                )

                item = QListWidgetItem(
                    f"{record['title']}\n"
                    f"#{record['id']} | "
                    f"{record['kind'].title()} | {due}"
                )

                self.reminder_list.addItem(item)

            for record in schedules:

                due = self.format_time(
                    record["next_run"]
                )

                item = QListWidgetItem(
                    f"{record['title']}\n"
                    f"#{record['id']} | "
                    f"{record['status'].title()} | "
                    f"Next: {due}"
                )

                self.schedule_list.addItem(item)

            if not reminders:

                self.reminder_list.addItem(
                    "No pending reminders."
                )

            if not schedules:

                self.schedule_list.addItem(
                    "No recurring schedules."
                )

            print("[AGENDA] Updated successfully.")

        except Exception as error:

            self.summary.setText(
                "Unable to retrieve your agenda."
            )

            print("[AGENDA ERROR]", str(error))
