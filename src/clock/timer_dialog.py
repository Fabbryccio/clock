"""Window-modal duration entry with validation only on confirmation."""

import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QLineEdit, QVBoxLayout, QWidget


class TimerDialog(QDialog):
    """Collect a whole-minute duration without modifying the active countdown."""

    def __init__(self, parent: QWidget) -> None:
        """Create the dialog with 30 minutes and no initial validation error.

        @param parent Clock window blocked while this dialog is open.
        """
        super().__init__(parent)
        self.setWindowTitle("Set timer")
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.minutes: int | None = None
        layout = QVBoxLayout(self)
        label = QLabel("Duration in minutes (1–360):", self)
        self.input = QLineEdit("30", self)
        label.setBuddy(self.input)
        layout.addWidget(label)
        layout.addWidget(self.input)
        self.error = QLabel(self)
        self.error.setStyleSheet("color: #C00000;")
        self.error.setWordWrap(True)
        self.error.hide()
        layout.addWidget(self.error)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                        | QDialogButtonBox.StandardButton.Cancel, self)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setDefault(True)
        self.input.returnPressed.connect(self.accept)
        layout.addWidget(self.buttons)
        self.input.selectAll()
        self.input.setFocus()

    def accept(self) -> None:
        """Validate on OK/Enter, preserving invalid input for inline correction."""
        text = self.input.text().strip()
        significant = text.lstrip("0") or "0"
        if not text:
            message = "Enter a duration in minutes."
        elif not re.fullmatch(r"[0-9]+", text):
            message = "Enter a whole number from 1 to 360 (no fractions)."
        elif len(significant) > 3 or not 1 <= int(significant) <= 360:
            message = "Duration must be between 1 and 360 minutes."
        else:
            self.minutes = int(significant)
            super().accept()
            return
        self.error.setText(message)
        self.error.show()
        self.input.setFocus()
