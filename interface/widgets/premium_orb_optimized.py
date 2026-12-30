import math

from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import (
    QPainter, QColor, QRadialGradient
)
from PySide6.QtWidgets import QWidget


class PremiumOrb(QWidget):

    COLORS = {
        "standby": "#818cf8",
        "listening": "#34d399",
        "thinking": "#a78bfa",
        "speaking": "#38bdf8",
        "error": "#f87171"
    }

    def __init__(self, parent=None):

        super().__init__(parent)

        self.state = "standby"
        self.phase = 0.0

        self.setMinimumSize(180, 180)

        self.timer = QTimer(self)
        self.timer.setInterval(40)
        self.timer.timeout.connect(self.animate)

    def update_animation(self):

        active = self.state in {
            "listening",
            "thinking",
            "speaking"
        }

        if active and self.isVisible() and not self.window().isMinimized():

            if not self.timer.isActive():
                self.timer.start()

        else:

            self.timer.stop()

        self.update()

    def showEvent(self, event):

        super().showEvent(event)
        self.update_animation()

    def hideEvent(self, event):

        self.timer.stop()
        super().hideEvent(event)

    def set_state(self, state):

        state = state.casefold()

        if state not in self.COLORS:
            return

        self.state = state
        self.update_animation()

    def animate(self):

        if not self.isVisible() or self.window().isMinimized():

            self.timer.stop()
            return

        self.phase = (
            self.phase + 0.12
        ) % (2 * math.pi)

        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        size = min(self.width(), self.height())

        painter.translate(
            self.width() / 2,
            self.height() / 2
        )

        painter.scale(size / 260, size / 260)

        color = QColor(self.COLORS[self.state])

        radius = 65

        if self.timer.isActive():

            radius += math.sin(self.phase) * 3

        halo = QRadialGradient(0, 0, 120)

        glow = QColor(color)
        glow.setAlpha(60)

        clear = QColor(color)
        clear.setAlpha(0)

        halo.setColorAt(0, glow)
        halo.setColorAt(1, clear)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)

        painter.drawEllipse(
            QRectF(-120, -120, 240, 240)
        )

        sphere = QRadialGradient(
            -radius * 0.35,
            -radius * 0.4,
            radius * 1.6
        )

        sphere.setColorAt(0, QColor("#eef2ff"))
        sphere.setColorAt(0.35, color)
        sphere.setColorAt(0.8, color.darker(180))
        sphere.setColorAt(1, QColor("#111322"))

        painter.setBrush(sphere)

        painter.drawEllipse(
            QRectF(
                -radius, -radius,
                radius * 2, radius * 2
            )
        )

        painter.end()
