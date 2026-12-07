from PySide6.QtWidgets import (
    QSpinBox,
    QDoubleSpinBox,
    QTimeEdit,
    QDateEdit,
    QDateTimeEdit,
)
from PySide6.QtGui import QWheelEvent


class NoScrollSpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)

    def wheelEvent(self, event: QWheelEvent):
        event.ignore()  # ignore the wheel event to prevent scrolling


class NoScrollDoubleSpinBox(QDoubleSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)

    def wheelEvent(self, event: QWheelEvent):
        event.ignore()  # ignore the wheel event to prevent scrolling


class NoScrollTimeEdit(QTimeEdit):
    def __init__(self, parent=None):
        super().__init__(parent)

    def wheelEvent(self, event: QWheelEvent):
        event.ignore()  # ignore the wheel event to prevent scrolling


class NoScrollDateEdit(QDateEdit):
    def __init__(self, parent=None):
        super().__init__(parent)

    def wheelEvent(self, event: QWheelEvent):
        event.ignore()  # ignore the wheel event to prevent scrolling


class NoScrollDateTimeEdit(QDateTimeEdit):
    def __init__(self, parent=None):
        super().__init__(parent)

    def wheelEvent(self, event: QWheelEvent):
        event.ignore()  # ignore the wheel event to prevent scrolling
