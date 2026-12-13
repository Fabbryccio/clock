"""Application entry point and startup error reporting."""

import sys
import traceback
import argparse

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from clock import __version__
from clock.window import ClockWindow


def main() -> int:
    """Start the clock and return the Qt event-loop exit status."""
    app = QApplication(sys.argv)
    app.setApplicationName("Clock")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("WallClock")
    app.setQuitOnLastWindowClosed(True)
    parser = argparse.ArgumentParser(description="Classic Windows wall clock")
    parser.add_argument("--smoke-test", action="store_true",
                        help="Open briefly and exit for package verification")
    options = parser.parse_args(sys.argv[1:])

    def report_error(error_type, value, tb):
        details = "".join(traceback.format_exception(error_type, value, tb))
        QMessageBox.critical(None, "Clock error", details)
        app.exit(1)

    sys.excepthook = report_error
    try:
        window = ClockWindow()
        screen = app.primaryScreen().availableGeometry()
        window.move(screen.center() - window.rect().center())
        window.show()
        if options.smoke_test:
            QTimer.singleShot(1500, window.close)
        return app.exec()
    except Exception:
        report_error(*sys.exc_info())
        return 1
