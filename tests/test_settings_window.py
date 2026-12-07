from unittest.mock import MagicMock
import pytest
from settings_window import SettingsWindow
import config as cfg


def test_get_monitor_icon_path(qapp):
    window = SettingsWindow.__new__(SettingsWindow)
    window.theme = "Dark"
    window.is_laptop = True

    laptop_monitor = MagicMock()
    laptop_monitor.device_name = r"\\.\DISPLAY1"

    external_monitor = MagicMock()
    external_monitor.device_name = r"\\.\DISPLAY2"

    window.monitors_dict = {
        "laptop_serial": laptop_monitor,
        "external_serial": external_monitor,
    }

    # Test with Monitor object
    assert window.get_monitor_icon_path(laptop_monitor) == cfg.icons["laptop"]["Dark"]
    assert window.get_monitor_icon_path(external_monitor) == cfg.icons["monitor"]["Dark"]

    # Test lookup by serial
    assert window.get_monitor_icon_path("laptop_serial") == cfg.icons["laptop"]["Dark"]
    assert window.get_monitor_icon_path("external_serial") == cfg.icons["monitor"]["Dark"]

    # When not a laptop
    window.is_laptop = False
    assert window.get_monitor_icon_path(laptop_monitor) == cfg.icons["monitor"]["Dark"]
    assert window.get_monitor_icon_path(external_monitor) == cfg.icons["monitor"]["Dark"]

    # Theme switching
    window.theme = "Light"
    window.is_laptop = True
    assert window.get_monitor_icon_path(laptop_monitor) == cfg.icons["laptop"]["Light"]
    assert window.get_monitor_icon_path(external_monitor) == cfg.icons["monitor"]["Light"]


def test_save_adjustment_data_apply_flag(qapp):
    window = SettingsWindow.__new__(SettingsWindow)
    mock_main = MagicMock()
    window.main_window = mock_main
    window.settings = MagicMock()
    window.time_adjustment_frames = []

    # apply=False (used when clicking "Add time" button)
    window.save_adjustment_data(apply=False)
    assert window.settings.set.called
    assert not mock_main.update_time_adjustment.called
    assert not mock_main.execute_recent_task.called

    # apply=True (used when user adjusts slider or time)
    window.save_adjustment_data(apply=True)
    assert mock_main.update_time_adjustment.called


def test_accent_push_button(qapp):
    from custom_widgets.custom_buttons import AccentPushButton
    from PySide6.QtWidgets import QStyle, QStyleOptionButton

    btn = AccentPushButton("Accent")
    opt = QStyleOptionButton()
    btn.initStyleOption(opt)

    # State_On flag is set for native accent rendering
    assert bool(opt.state & QStyle.StateFlag.State_On) is True
    assert btn.isCheckable() is True
    assert btn.isChecked() is True

    # Click triggers clicked signal but does not uncheck
    clicked = []
    btn.clicked.connect(lambda: clicked.append(True))
    btn.click()
    assert clicked == [True]
    assert btn.isChecked() is True

