"""Scalable vector rendering of the classic clock face."""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QIcon, QPainter, QPen, QPixmap

from clock.angles import HandAngles

OUTER_RIM_COLOR = "#161616"
SECOND_HAND_COLOR = "#C81022"


def draw_clock(painter: QPainter, bounds: QRectF, angles: HandAngles,
               remaining_minutes: int | None = None, gold: bool = False) -> None:
    """Draw a dial in a centered 894-unit coordinate system.

    @param painter Active painter owned by the caller.
    @param bounds Available logical rectangle.
    @param angles Clockwise hand angles measured from twelve o'clock.
    @param remaining_minutes Timer text; None omits the text.
    @param gold Whether the notification is in its gold background phase.
    """
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    painter.translate(bounds.center())
    scale = min(bounds.width(), bounds.height()) / 894
    painter.scale(scale, scale)
    painter.translate(-447, -447)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(OUTER_RIM_COLOR))
    painter.drawEllipse(QPointF(447, 447), 445, 445)
    painter.setBrush(QColor("#FFD700") if gold else Qt.GlobalColor.white)
    painter.drawEllipse(QPointF(447, 447), 413, 413)
    for index in range(60):
        painter.save()
        painter.translate(447, 447)
        painter.rotate(index * 6)
        painter.setPen(QPen(QColor("#101010"), 9 if index % 5 == 0 else 1.8))
        painter.drawLine(QPointF(0, -387), QPointF(0, -360 if index % 5 == 0 else -365))
        painter.restore()
    font = QFont("Arial")
    font.setPixelSize(126)
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor("black"))
    metrics = QFontMetricsF(font)
    for number in range(1, 13):
        angle = math.radians(number * 30)
        center = QPointF(447 + 311 * math.sin(angle), 447 - 311 * math.cos(angle))
        text = str(number)
        ink = metrics.tightBoundingRect(text)
        painter.drawText(center - ink.center(), text)
    if remaining_minutes is not None:
        timer_font = QFont("Arial")
        timer_font.setPixelSize(63)
        painter.setFont(timer_font)
        painter.setPen(QColor(SECOND_HAND_COLOR))
        text = str(remaining_minutes)
        ink = QFontMetricsF(timer_font).tightBoundingRect(text)
        painter.drawText(QPointF(447, 447 + 311 / 2) - ink.center(), text)
    for angle, length, tail, width, color in (
        (angles.hours, 256, 60, 18, "#231f20"),
        (angles.minutes, 335, 63, 18, "#231f20"),
        (angles.seconds, 300, 123, 5, SECOND_HAND_COLOR),
    ):
        painter.save()
        painter.translate(447, 447)
        painter.rotate(angle)
        painter.setPen(QPen(QColor(color), width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
        painter.drawLine(QPointF(0, tail), QPointF(0, -length))
        painter.restore()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#231f20"))
    painter.drawEllipse(QPointF(447, 447), 21, 21)
    painter.setBrush(QColor("#c7c7c7"))
    painter.drawEllipse(QPointF(447, 447), 11, 11)
    painter.restore()


def clock_icon() -> QIcon:
    """Return a vector-generated icon without an external runtime asset."""
    icon = QIcon()
    for size in (16, 32, 48, 64, 128, 256):
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        draw_clock(painter, QRectF(0, 0, size, size), HandAngles(305, 60, 180))
        painter.end()
        icon.addPixmap(pixmap)
    return icon
