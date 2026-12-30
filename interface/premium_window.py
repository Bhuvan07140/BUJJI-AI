from interface.agenda_panel import AgendaPanel
from interface.system_panel import SystemPanel
from interface.floating_assistant import FloatingAssistant
from PySide6.QtCore import QThread, QTimer
import os
import signal
from PySide6.QtGui import QTextCursor
from interface.live_voice_worker import LiveVoiceWorker
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel,
    QPushButton, QLineEdit,
    QPlainTextEdit, QVBoxLayout,
    QHBoxLayout, QMessageBox, QApplication
)

from interface.widgets.premium_orb import PremiumOrb


class PremiumWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("BUJJI - Personal Intelligence")
        self.resize(960, 720)
        self.setMinimumSize(640, 560)

        self.setStyleSheet("""
            QWidget {
                background: #0b0d12;
                color: #e8eaf0;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLabel#brand {
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#greeting {
                font-size: 30px;
                font-weight: bold;
            }

            QLabel#muted {
                color: #9299aa;
                font-size: 12px;
            }

            QPushButton {
                background: #171a23;
                color: #c7d2fe;
                border: 1px solid #292d3a;
                border-radius: 12px;
                padding: 12px;
            }

            QPushButton:hover {
                background: #24283a;
                border-color: #818cf8;
            }

            QLineEdit, QPlainTextEdit {
                background: #151821;
                border: 1px solid #292d3a;
                border-radius: 12px;
                padding: 12px;
            }

            QLineEdit:focus {
                border-color: #818cf8;
            }
        """)

        root = QWidget()
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 20, 28, 20)
        layout.setSpacing(12)

        header = QHBoxLayout()

        brand = QLabel("bujji.")
        brand.setObjectName("brand")

        self.status = QLabel("READY")
        self.status.setStyleSheet("color: #a5b4fc;")

        header.addWidget(brand)
        header.addStretch()
        header.addWidget(self.status)



        # PREMIUM FLOATING MODE

        self.floating = FloatingAssistant(self)

        mini_button = QPushButton("Mini mode")
        mini_button.clicked.connect(self.open_floating)

        header.addWidget(mini_button)


        # PREMIUM QUICK ACTIONS

        from PySide6.QtWidgets import QMenu

        quick_button = QPushButton("Quick actions")
        menu = QMenu(quick_button)

        groups = {
            "Applications": [
                ("Chrome", "open chrome"),
                ("Calculator", "open calculator"),
                ("Notepad", "open notepad")
            ],
            "Files": [
                ("Downloads", "open downloads folder"),
                ("Documents", "open documents folder"),
                ("Latest PDF", "open latest pdf in downloads")
            ],
            "System": [
                ("Battery", "battery percentage"),
                ("GPU status", "check GPU"),
                ("Current time", "what is the current time now")
            ],
            "Productivity": [
                ("Reminders", "show my reminders"),
                ("Alarms", "show my alarms"),
                ("Recent emails", "show recent emails")
            ]
        }

        for group, commands in groups.items():

            submenu = menu.addMenu(group)

            for label, command in commands:

                action = submenu.addAction(label)

                action.triggered.connect(
                    lambda checked=False, cmd=command:
                    self.run_quick_action(cmd)
                )

        quick_button.setMenu(menu)
        header.addWidget(quick_button)



        # PREMIUM AGENT PANEL

        self.agent_panel = None

        agent_button = QPushButton("Agent")

        agent_button.clicked.connect(
            self.open_agent_panel
        )

        header.addWidget(agent_button)

        layout.addLayout(header)

        self.worker_thread = None
        self.busy = False
        self.had_error = False
        self.closing_requested = False

        self.orb = PremiumOrb()
        layout.addWidget(self.orb, 1)

        greeting = QLabel("Hello, Ram.")
        greeting.setObjectName("greeting")
        greeting.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(greeting)

        self.subtitle = QLabel(
            "What can I do for you today?"
        )

        self.subtitle.setObjectName("muted")
        self.subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.subtitle)

        self.conversation = QPlainTextEdit()
        self.conversation.setMaximumBlockCount(500)
        self.conversation.setReadOnly(True)
        self.conversation.setMaximumHeight(140)

        self.conversation.setPlainText(
            "BUJJI: Speak or type a command. Voice backend loads on first use."
        )

        layout.addWidget(self.conversation)

        command_row = QHBoxLayout()

        self.command = QLineEdit()
        self.command.setPlaceholderText(
            "Ask Bujji anything..."
        )

        self.mic_button = QPushButton("Speak")
        self.mic_button.clicked.connect(self.start_voice)
        command_row.addWidget(self.mic_button)
        self.handsfree_button = QPushButton("Hands-free off")
        self.handsfree_button.clicked.connect(self.toggle_handsfree)
        command_row.addWidget(self.handsfree_button)
        self.handsfree_active = False

        send = QPushButton("Send")
        self.send_button = send

        send.clicked.connect(self.submit_command)

        self.command.returnPressed.connect(
            self.submit_command
        )

        command_row.addWidget(self.command, 1)
        command_row.addWidget(send)

        layout.addLayout(command_row)

        # PREMIUM SYSTEM PANEL

        self.system_panel = None

        system_button = QPushButton("System overview")

        system_button.clicked.connect(
            self.open_system_panel
        )

        layout.addWidget(system_button)

        # PREMIUM AGENDA PANEL

        self.agenda_panel = None

        agenda_button = QPushButton("Your agenda")

        agenda_button.clicked.connect(
            self.open_agenda_panel
        )

        layout.addWidget(agenda_button)

        # PREMIUM VISION CONTROLS

        vision_row = QHBoxLayout()

        vision_commands = [
            ("Analyze screen", "look at my screen"),
            ("Active app", "which application am i using"),
            ("Open apps", "what applications are open")
        ]

        for label, command in vision_commands:

            button = QPushButton(label)

            button.clicked.connect(
                lambda checked=False, cmd=command:
                self.run_vision_command(cmd)
            )

            vision_row.addWidget(button)

        layout.addLayout(vision_row)





        footer = QLabel(
            "PERSONAL INTELLIGENCE  |  DESIGNED BY RAM"
        )

        footer.setObjectName("muted")
        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(footer)

        # PREMIUM SYSTEM TRAY

        from interface.tray_controller import BujjiTray

        self.tray_controller = BujjiTray(self)

        background_button = QPushButton("Background")

        background_button.clicked.connect(
            self.tray_controller.hide_window
        )

        background_button.setEnabled(
            self.tray_controller.available
        )

        header.addWidget(background_button)
        self.shutdown_dialog = None
        self.shutdown_ticks = 0
        self.interrupted = False
        self.shutdown_timer = QTimer(self)
        self.shutdown_timer.setInterval(200)
        self.shutdown_timer.timeout.connect(self.poll_shutdown)
        signal.signal(signal.SIGINT, self.console_interrupt)
        self.shutdown_timer.start()


    def set_state(self, state):
        if self.closing_requested:
            return
        self.orb.set_state(state)
        self.status.setText(state.upper())
        self.subtitle.setText({
            "standby": "Say Hey Bujji." if self.handsfree_active else "Speak or type a command.",
            "listening": "Listening to you...",
            "thinking": "Working on your request...",
            "speaking": "Bujji is speaking...",
            "error": "Please check the message below."
        }.get(state, state))

    def toggle_handsfree(self):
        if self.closing_requested:
            return
        if self.handsfree_active:
            self.worker_thread.stop_handsfree()
            self.handsfree_button.setEnabled(False)
            self.subtitle.setText("Stopping after current audio operation...")
            return
        if self.busy or self.closing_requested:
            return
        self.handsfree_active = True
        self.handsfree_button.setText("Stop hands-free")
        self.start_job("handsfree")

    def start_voice(self):
        self.start_job("voice")

    def submit_command(self):
        text = self.command.text().strip()
        if text and not self.busy:
            self.command.clear()
            self.start_job("typed", text)

    def start_job(self, mode, text=""):
        if self.busy or self.closing_requested:
            return
        self.busy = True
        self.had_error = False
        self.command.setEnabled(False)
        self.send_button.setEnabled(False)
        self.mic_button.setEnabled(False)
        self.set_state("thinking")
        if self.worker_thread is None:
            self.worker_thread = LiveVoiceWorker(self)
            self.worker_thread.state.connect(self.set_state)
            self.worker_thread.heard.connect(self.show_heard)
            self.worker_thread.reply.connect(self.show_reply)
            self.worker_thread.error.connect(self.show_error)
            self.worker_thread.idle.connect(self.finish_request)
            self.worker_thread.shutdown_requested.connect(self.request_shutdown)
            self.worker_thread.window_action.connect(self.apply_window_action)
            self.worker_thread.finished.connect(self.worker_stopped)
            self.worker_thread.start()
        if mode == "handsfree":
            self.worker_thread.handsfree_stop.clear()
        else:
            self.handsfree_button.setEnabled(False)
        self.worker_thread.submit(mode, text)

    def show_heard(self, text):
        self.conversation.appendPlainText("Ram: " + text)

    def show_reply(self, text):
        self.conversation.appendPlainText("BUJJI: " + text)

    def show_error(self, text):
        self.had_error = True
        self.conversation.appendPlainText("Error: " + text)

    def apply_window_action(self, action):
        if self.closing_requested:
            return
        if action == "mini":
            self.open_floating()
        else:
            self.floating.hide()
            if action == "maximize":
                self.showMaximized()
            else:
                self.showNormal()
            self.raise_()
            self.activateWindow()

    def console_interrupt(self, signum, frame):
        self.interrupted = True

    def request_shutdown(self):
        self.close()

    def workers_busy(self):
        return (self.worker_thread is not None or
                (self.system_panel is not None and self.system_panel.thread is not None) or
                (self.agent_panel is not None and self.agent_panel.worker is not None))

    def poll_shutdown(self):
        if self.interrupted:
            self.interrupted = False
            self.request_shutdown()
        if not self.closing_requested:
            return
        if not self.workers_busy():
            self.close()
            return
        self.shutdown_ticks += 1
        if self.shutdown_ticks == 25:
            self.offer_force_exit()

    def offer_force_exit(self):
        if not self.closing_requested or not self.workers_busy() or self.shutdown_dialog is not None:
            return
        self.floating.hide()
        self.showNormal()
        box = QMessageBox(self)
        box.setWindowTitle("BUJJI is still stopping")
        box.setText("An operation is still running. Force exit? Unfinished work may be lost.")
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        self.shutdown_dialog = box
        box.finished.connect(self.force_exit_decision)
        box.open()

    def force_exit_decision(self, result):
        box = self.shutdown_dialog
        self.shutdown_dialog = None
        if box is not None:
            box.deleteLater()
        if result == int(QMessageBox.StandardButton.Yes) and self.workers_busy():
            os._exit(1)
        self.subtitle.setText("Waiting for active operations to finish.")

    def finish_request(self):
        self.busy = False
        if self.closing_requested:
            return
        self.handsfree_active = False
        self.handsfree_button.setText("Hands-free off")
        self.handsfree_button.setEnabled(True)
        self.set_state("error" if self.had_error else "standby")
        self.command.setEnabled(True)
        self.send_button.setEnabled(True)
        self.mic_button.setEnabled(True)
        if self.closing_requested:
            self.close()

    def worker_stopped(self):
        worker = self.worker_thread
        self.worker_thread = None
        if worker is not None:
            worker.deleteLater()
        if self.closing_requested:
            self.close()

    def closeEvent(self, event):
        if not self.closing_requested:
            self.closing_requested = True
            self.shutdown_ticks = 0
            self.centralWidget().setEnabled(False)
            self.subtitle.setText("Stopping BUJJI...")
            self.orb.set_state("standby")
            self.floating.hide()
            if self.worker_thread is not None:
                self.worker_thread.request_stop()
        if self.workers_busy():
            event.ignore()
            return
        self.shutdown_timer.stop()
        if self.shutdown_dialog is not None:
            self.shutdown_dialog.close()
        self.tray_controller.tray.hide()
        self.floating.hide()
        super().closeEvent(event)
        QApplication.instance().quit()

    def open_floating(self):
        if self.closing_requested:
            return

        screen = self.screen().availableGeometry()

        self.floating.move(
            screen.right() - self.floating.width() - 20,
            screen.bottom() - self.floating.height() - 20
        )

        self.floating.show()
        self.floating.raise_()
        self.hide()

        print("[MINI MODE] Activated.")


    def open_system_panel(self):
        if self.closing_requested:
            return

        if self.system_panel is None:

            self.system_panel = SystemPanel(self)

        self.system_panel.show()
        self.system_panel.raise_()
        self.system_panel.refresh()


    def open_agenda_panel(self):
        if self.closing_requested:
            return

        if self.agenda_panel is None:

            self.agenda_panel = AgendaPanel(self)

        self.agenda_panel.refresh()
        self.agenda_panel.show()
        self.agenda_panel.raise_()


    def run_vision_command(self, command):

        if self.closing_requested:
            return

        if self.busy:

            self.subtitle.setText(
                "Finish the current request or stop "
                "hands-free mode before using this control."
            )

            return

        self.start_job("typed", command)


    def run_quick_action(self, command):

        if self.closing_requested:
            return

        if self.busy:
            self.subtitle.setText(
                "Stop hands-free mode or finish "
                "the current request first."
            )
            return

        self.start_job("typed", command)


    def open_agent_panel(self):

        if self.closing_requested:
            return

        if self.busy:
            self.subtitle.setText(
                "Stop hands-free mode before "
                "starting an agent task."
            )
            return

        from interface.agent_panel import AgentPanel

        if self.agent_panel is None:

            self.agent_panel = AgentPanel(self)

        self.agent_panel.exec()
