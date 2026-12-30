import sys

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox
)

from core.single_instance import SingleInstance


def main():

    guard = SingleInstance()

    try:

        app = QApplication(sys.argv)

        app.setApplicationName("BUJJI")

        if guard.already_running:

            QMessageBox.information(
                None,
                "BUJJI",
                "BUJJI is already running. "
                "Check the Windows system tray."
            )

            return 0

        from interface.premium_window import PremiumWindow

        window = PremiumWindow()
        window.show()

        return app.exec()

    finally:

        guard.release()


if __name__ == "__main__":
    sys.exit(main())
