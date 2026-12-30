from PySide6.QtCore import Qt, QObject
from PySide6.QtGui import (
    QIcon, QPixmap, QPainter,
    QColor, QRadialGradient
)
from PySide6.QtWidgets import (
    QSystemTrayIcon, QMenu
)


class BujjiTray(QObject):

    def __init__(self, window):

        super().__init__(window)

        self.window = window

        self.tray = QSystemTrayIcon(self)

        self.tray.setIcon(self.create_icon())

        self.tray.setToolTip(
            "BUJJI - Personal Intelligence"
        )

        self.menu = QMenu()

        self.menu.setStyleSheet("""
            QMenu {
                background: #171a23;
                color: #e8eaf0;
                border: 1px solid #343849;
                padding: 6px;
            }

            QMenu::item {
                padding: 9px 24px;
            }

            QMenu::item:selected {
                background: #343957;
            }
        """)

        self.menu.addAction(
            "Open BUJJI",
            self.restore
        )

        self.menu.addAction(
            "Mini mode",
            self.mini
        )

        self.menu.addAction(
            "Run in background",
            self.hide_window
        )

        self.menu.addSeparator()

        self.menu.addAction(
            "Toggle hands-free",
            self.toggle_voice
        )

        self.menu.addSeparator()

        self.menu.addAction(
            "Exit BUJJI",
            self.shutdown
        )

        self.tray.setContextMenu(self.menu)

        self.tray.activated.connect(
            self.on_activated
        )

        self.available = (
            QSystemTrayIcon.isSystemTrayAvailable()
        )

        if self.available:
            self.tray.show()

        print("[SYSTEM TRAY] Available:", self.available)

    def create_icon(self):

        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        gradient = QRadialGradient(22, 20, 45)

        gradient.setColorAt(
            0, QColor("#eef2ff")
        )

        gradient.setColorAt(
            0.4, QColor("#818cf8")
        )

        gradient.setColorAt(
            1, QColor("#312e81")
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        painter.drawEllipse(5, 5, 54, 54)

        painter.end()

        return QIcon(pixmap)

    def restore(self):
        if self.window.closing_requested:
            return

        self.window.floating.hide()
        self.window.showNormal()
        self.window.raise_()
        self.window.activateWindow()

    def mini(self):

        self.window.open_floating()

    def hide_window(self):

        if not self.available:
            return

        if self.window.closing_requested:
            return

        self.window.floating.hide()
        self.window.hide()

        self.tray.showMessage(
            "BUJJI",
            "Running in the background.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

        print("[BACKGROUND MODE] Activated.")

    def toggle_voice(self):

        if not self.window.closing_requested:
            self.window.toggle_handsfree()

    def on_activated(self, reason):

        if reason in {
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick
        }:

            self.restore()

    def shutdown(self):

        self.window.request_shutdown()
