from unittest.mock import MagicMock
from custom_widgets.settings_frames import BreakReminderSettingFrame


def test_break_reminder_progress_bar_disabled(qapp):
    main_window = MagicMock()
    main_window.color_theme = "Dark"
    main_window.enable_break_reminders = False
    main_window.time_active = 900
    main_window.break_notification_interval = 30

    frame = BreakReminderSettingFrame(main_window)
    frame.update_progress()

    assert frame.progress_bar.value() == 0
    assert frame.progress_label.text() == "Disabled"


def test_break_reminder_progress_bar_enabled(qapp):
    main_window = MagicMock()
    main_window.color_theme = "Dark"
    main_window.enable_break_reminders = True
    main_window.time_active = 600

    frame = BreakReminderSettingFrame(main_window)
    frame.interval_spinbox.setValue(30)
    frame.update_progress()

    assert frame.progress_bar.value() == 600
    assert "20 min remaining" in frame.progress_label.text()


def test_break_reminder_on_enable_toggled_resets_time(qapp):
    main_window = MagicMock()
    main_window.color_theme = "Dark"
    main_window.enable_break_reminders = True
    main_window.time_active = 600
    main_window.saved_time = 30

    frame = BreakReminderSettingFrame(main_window)
    frame.on_enable_toggled(False)

    assert main_window.time_active == 0
    assert main_window.saved_time == 0
    assert frame.progress_bar.value() == 0
