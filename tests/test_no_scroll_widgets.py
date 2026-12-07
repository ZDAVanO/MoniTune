import pytest
from PySide6.QtGui import QWheelEvent
from PySide6.QtCore import QPointF, QPoint, Qt, QTime, QDate, QDateTime
from custom_widgets import (
    NoScrollSpinBox,
    NoScrollDoubleSpinBox,
    NoScrollTimeEdit,
    NoScrollDateEdit,
    NoScrollDateTimeEdit,
    NoScrollComboBox,
)


def _create_wheel_event(delta_y=120):
    return QWheelEvent(
        QPointF(10, 10),
        QPointF(10, 10),
        QPoint(0, 0),
        QPoint(0, delta_y),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )


def test_no_scroll_spinbox(qapp):
    spinbox = NoScrollSpinBox()
    spinbox.setRange(0, 100)
    spinbox.setValue(50)

    event = _create_wheel_event(delta_y=120)
    spinbox.wheelEvent(event)

    assert not event.isAccepted()
    assert spinbox.value() == 50


def test_no_scroll_double_spinbox(qapp):
    spinbox = NoScrollDoubleSpinBox()
    spinbox.setRange(0.0, 100.0)
    spinbox.setValue(25.5)

    event = _create_wheel_event(delta_y=120)
    spinbox.wheelEvent(event)

    assert not event.isAccepted()
    assert spinbox.value() == 25.5


def test_no_scroll_time_edit(qapp):
    time_edit = NoScrollTimeEdit()
    initial_time = QTime(12, 30)
    time_edit.setTime(initial_time)

    event = _create_wheel_event(delta_y=120)
    time_edit.wheelEvent(event)

    assert not event.isAccepted()
    assert time_edit.time() == initial_time


def test_no_scroll_date_edit(qapp):
    date_edit = NoScrollDateEdit()
    initial_date = QDate(2026, 11, 15)
    date_edit.setDate(initial_date)

    event = _create_wheel_event(delta_y=120)
    date_edit.wheelEvent(event)

    assert not event.isAccepted()
    assert date_edit.date() == initial_date


def test_no_scroll_datetime_edit(qapp):
    datetime_edit = NoScrollDateTimeEdit()
    initial_dt = QDateTime(QDate(2026, 11, 15), QTime(12, 30))
    datetime_edit.setDateTime(initial_dt)

    event = _create_wheel_event(delta_y=120)
    datetime_edit.wheelEvent(event)

    assert not event.isAccepted()
    assert datetime_edit.dateTime() == initial_dt


def test_no_scroll_combobox(qapp):
    combo = NoScrollComboBox()
    combo.addItems(["A", "B", "C"])
    combo.setCurrentIndex(0)

    event = _create_wheel_event(delta_y=120)
    combo.wheelEvent(event)

    assert not event.isAccepted()
    assert combo.currentIndex() == 0
