import logging
from pathlib import Path
import time

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QHBoxLayout,
    QComboBox,
    QFrame,
    QCheckBox,
    QLineEdit,
    QTimeEdit,
    QSizePolicy,
    QSpacerItem,
    QMessageBox,
    QFileDialog,
    QSpinBox,
    QProgressBar,
)
from PySide6.QtCore import (
    Qt,
    QTimer,
    QTime,
    QSize,
)
from PySide6.QtGui import QIcon

from custom_widgets.custom_comboboxes import NoScrollComboBox
from custom_widgets.custom_sliders import NoScrollSlider
from custom_widgets.custom_spinboxes import NoScrollSpinBox, NoScrollTimeEdit
from custom_widgets.custom_widgets import SeparatorLine, FadingWidget
from services.settings_manager import get_settings
from utils.monitor_utils import get_monitors
from utils.utils import check_github_update_available
import config as cfg
import resources_rc
from config import tray_icons

logger = logging.getLogger(__name__)


# MARK: BaseSettingFrame
class BaseSettingFrame(QFrame):
    def __init__(self, 
                 title: str, 
                 descr: str = None):
        super().__init__(frameShape=QFrame.Shape.StyledPanel)

        self.setObjectName("SettingFrame")

        self.layout_ = QVBoxLayout(self)
        # self.layout_.setContentsMargins(0, 0, 0, 0)
        # self.layout_.setSpacing(0)

        # Title bar
        self.title_layout = QHBoxLayout()
        # self.title_layout.setContentsMargins(9, 0, 9, 0)
        self.title_layout.setSpacing(6)

        # Description block
        if title:
            descr_widget = QWidget()
            descr_widget.setSizePolicy(QSizePolicy.Policy.Expanding, 
                                       QSizePolicy.Policy.Preferred)
            # descr_widget.setStyleSheet("background-color: red;")

            self.descr_layout = QVBoxLayout(descr_widget)
            self.descr_layout.setContentsMargins(2, 0, 0, 0)
            self.descr_layout.setSpacing(0)

            self.title_label = QLabel(title)
            self.title_label.setWordWrap(True)
            # self.title_label.setStyleSheet("background-color: blue;")
            self.descr_layout.addWidget(self.title_label)

            if descr:
                fading_widget = FadingWidget(fade_opacity=0.75, duration=300)

                self.descr_label = QLabel(descr)
                # self.descr_label.setStyleSheet("background-color: green;")
                self.descr_label.setWordWrap(True)
                fading_widget.box_layout.addWidget(self.descr_label)

                self.descr_layout.addWidget(fading_widget)

            self.title_layout.addWidget(descr_widget)

        self.layout_.addLayout(self.title_layout)

    # MARK: highlight_frame()
    def highlight_frame(self):
        self.setStyleSheet("""
            QFrame#SettingFrame {
                border: 2px solid #4cd964;
                border-radius: 6px;
            }
            """)
        # QTimer.singleShot(5000, lambda: self.setStyleSheet(""))


# MARK: SettingFrame
class SettingFrame(BaseSettingFrame):
    def __init__(self, 
                 settings_window, 
                 title : str = None,
                 descr : str = None,
                 ):
        super().__init__(title=title, descr=descr)

        # Original:
        # self.setSizePolicy(QSizePolicy.Policy.Preferred, 
        #                    QSizePolicy.Policy.Fixed)
        # Preferred vertical policy allows cards to adapt height to wrapped text
        # without leaving residual layout space that expands adjacent gaps:
        self.setSizePolicy(QSizePolicy.Policy.Preferred, 
                           QSizePolicy.Policy.Preferred)

        self.layout_.setContentsMargins(0, 0, 0, 0)
        self.layout_.setSpacing(0)
        self.title_layout.setContentsMargins(9, 9, 9, 6)

        self.layout_.addWidget(SeparatorLine(color=cfg.colors["s_sep"][settings_window.color_theme]))

        # Content area
        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(9, 7, 9, 9)
        self.content_layout.setSpacing(6)
        self.layout_.addLayout(self.content_layout)




# MARK: BaseToggleButton
class BaseToggleButton(QPushButton):
    def __init__(self, 
                 tool_tip=None, 
                 initial_state=False, 
                 callback=None):
        super().__init__()

        self.callback = callback

        # self.setMinimumSize(77, 28)
        self.setCheckable(True)
        self.setChecked(initial_state)
        self.setText("Enabled" if initial_state else "Disabled")

        if tool_tip:
            self.setToolTip(tool_tip)

        self.toggled.connect(self.on_toggle)

    # MARK: on_toggle()
    def on_toggle(self, checked):
        logger.info(f"toggle button - {checked}")
        self.setText("Enabled" if checked else "Disabled")

        if callable(self.callback):
            self.callback(checked)


# MARK: SettingToggleButton
class SettingToggleButton(BaseToggleButton):
    def __init__(self, 
                 main_window, 
                 tool_tip,
                 setting_name, 
                 reg_setting_name, 
                 callback=None, 
                 after_restart=False):
        
        

        # Get current state from main_window before initializing base class
        checked = getattr(main_window, setting_name)
        
        super().__init__(
            tool_tip=tool_tip,
            initial_state=checked,
            callback=callback
        )

        self.setMinimumSize(77, 28)

        self.main_window = main_window
        self.setting_name = setting_name
        self.reg_setting_name = reg_setting_name
        self.after_restart = after_restart

    # Override on_toggle
    def on_toggle(self, checked):
        logger.info(f"toggle {self.setting_name} - {checked}")
        self.setText("Enabled" if checked else "Disabled")

        if not self.after_restart:
            setattr(self.main_window, self.setting_name, checked)

        get_settings().set(self.setting_name, checked)

        if callable(self.callback):
            self.callback(checked)



# # MARK: SettingToggleButton
# class SettingToggleButton(QPushButton):
#     def __init__(self, 
#                  main_window, 
#                  tool_tip,
#                  setting_name, 
#                  reg_setting_name, 
#                  callback=None, 
#                  after_restart=False):
#         super().__init__()

#         self.main_window = main_window
#         self.setting_name = setting_name
#         self.reg_setting_name = reg_setting_name
#         self.callback = callback
#         self.after_restart = after_restart

#         self.setMinimumSize(77, 28)
#         self.setCheckable(True)

#         checked = getattr(self.main_window, self.setting_name)
#         self.setChecked(checked)
#         self.setText("Enabled" if checked else "Disabled")
        
#         if tool_tip:
#             self.setToolTip(tool_tip)

#         self.toggled.connect(self.on_toggle)
        
#     # MARK: on_toggle()
#     def on_toggle(self, checked):
#         logger.info(f"toggle {self.setting_name} - {checked}")
#         self.setText("Enabled" if checked else "Disabled")

#         # print(self.sizeHint().width())
#         # print(self.height())

#         if not self.after_restart:
#             setattr(self.main_window, self.setting_name, checked)
#         reg_write_bool(cfg.REGISTRY_PATH, self.reg_setting_name, checked)
#         if callable(self.callback):
#             self.callback(checked)



# MARK: SettingToggleFrame
class SettingToggleFrame(BaseSettingFrame):
    def __init__(self, 
                 main_window,
                 title: str, 
                 descr: str, 
                 setting_name, 
                 reg_setting_name, 
                 callback = None,
                 after_restart=False,
                 ):
        super().__init__(title=title, descr=descr)
        
        self.btn = SettingToggleButton(main_window=main_window,
                                       tool_tip=None,
                                       setting_name=setting_name,
                                       reg_setting_name=reg_setting_name,
                                       callback=callback,
                                       after_restart=after_restart)
        self.title_layout.addWidget(self.btn, alignment=Qt.AlignmentFlag.AlignRight)


# MARK: SettingButtonFrame
class SettingButtonFrame(BaseSettingFrame):
    def __init__(self, 
                 title: str, 
                 descr: str = None, 
                 button_text: str = None, 
                 callback = None):
        super().__init__(title=title, descr=descr)
        
        if not button_text:
            button_text = title

        self.btn = QPushButton(button_text)
        self.btn.setStyleSheet("padding: 7px 18px;") # padding: 5px 15px;
        self.btn.setSizePolicy(QSizePolicy.Policy.Fixed, 
                               QSizePolicy.Policy.Fixed)
        if callback:
            self.btn.clicked.connect(callback)
        self.title_layout.addWidget(self.btn, alignment=Qt.AlignmentFlag.AlignRight)


# MARK: BreakReminderSettingFrame
class BreakReminderSettingFrame(SettingFrame):
    def __init__(self, main_window):
        super().__init__(settings_window=main_window, 
                         title="Eye Break Reminder", 
                         descr="Get reminders to rest your eyes.")
        self.main_window = main_window

        self.enable_toggle = SettingToggleButton(
            main_window=main_window,
            tool_tip=None,
            setting_name="enable_break_reminders",
            reg_setting_name="EnableBreakReminders",
            callback=self.on_enable_toggled
        )
        self.title_layout.addWidget(self.enable_toggle, alignment=Qt.AlignmentFlag.AlignRight)

        self.sub_options_widget = QWidget()
        sub_layout = QVBoxLayout(self.sub_options_widget)
        sub_layout.setContentsMargins(0, 4, 0, 0)
        sub_layout.setSpacing(8)

        # 1) Idle Detection Sub-Row
        row1 = QWidget()
        r1_layout = QHBoxLayout(row1)
        r1_layout.setContentsMargins(0, 0, 0, 0)
        r1_layout.setSpacing(6)

        r1_info = QWidget()
        r1_info.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        r1_info_layout = QVBoxLayout(r1_info)
        r1_info_layout.setContentsMargins(0, 0, 0, 0)
        r1_info_layout.setSpacing(0)
        r1_title = QLabel("Idle Detection")
        r1_descr = QLabel("Pause and reset timer when idle. If disabled, reminders trigger at fixed intervals.")
        r1_descr.setWordWrap(True)
        fading_descr1 = FadingWidget(fade_opacity=0.75, duration=300)
        fading_descr1.box_layout.addWidget(r1_descr)
        r1_info_layout.addWidget(r1_title)
        r1_info_layout.addWidget(fading_descr1)

        self.idle_toggle = SettingToggleButton(
            main_window=main_window,
            tool_tip=None,
            setting_name="enable_idle_detection",
            reg_setting_name="EnableIdleDetection"
        )
        r1_layout.addWidget(r1_info)
        r1_layout.addWidget(self.idle_toggle, alignment=Qt.AlignmentFlag.AlignRight)
        r1_layout.setStretch(0, 1)
        r1_layout.setStretch(1, 0)
        sub_layout.addWidget(row1)

        sub_layout.addWidget(SeparatorLine(color=cfg.colors["s_sep"][main_window.color_theme]))

        # 2) Reminder Interval Sub-Row
        row2 = QWidget()
        r2_layout = QHBoxLayout(row2)
        r2_layout.setContentsMargins(0, 0, 0, 0)
        r2_layout.setSpacing(6)

        r2_info = QWidget()
        r2_info.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        r2_info_layout = QVBoxLayout(r2_info)
        r2_info_layout.setContentsMargins(0, 0, 0, 0)
        r2_info_layout.setSpacing(0)
        r2_title = QLabel("Reminder Interval")
        r2_descr = QLabel("Time interval between break reminders.")
        r2_descr.setWordWrap(True)
        fading_descr2 = FadingWidget(fade_opacity=0.75, duration=300)
        fading_descr2.box_layout.addWidget(r2_descr)
        r2_info_layout.addWidget(r2_title)
        r2_info_layout.addWidget(fading_descr2)

        self.interval_spinbox = NoScrollSpinBox()
        self.interval_spinbox.setRange(1, 180)
        self.interval_spinbox.setSuffix(" min")
        self.interval_spinbox.setFixedWidth(115)
        settings = get_settings()
        current_interval = settings.break_notification_interval
        self.interval_spinbox.setValue(current_interval)
        setattr(main_window, "break_notification_interval", current_interval)
        self.interval_spinbox.valueChanged.connect(self.on_interval_changed)

        r2_layout.addWidget(r2_info)
        r2_layout.addWidget(self.interval_spinbox, alignment=Qt.AlignmentFlag.AlignRight)
        r2_layout.setStretch(0, 1)
        r2_layout.setStretch(1, 0)
        sub_layout.addWidget(row2)

        sub_layout.addWidget(SeparatorLine(color=cfg.colors["s_sep"][main_window.color_theme]))

        # 3) Idle Reset Threshold Sub-Row
        row3 = QWidget()
        r3_layout = QHBoxLayout(row3)
        r3_layout.setContentsMargins(0, 0, 0, 0)
        r3_layout.setSpacing(6)

        r3_info = QWidget()
        r3_info.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        r3_info_layout = QVBoxLayout(r3_info)
        r3_info_layout.setContentsMargins(0, 0, 0, 0)
        r3_info_layout.setSpacing(0)
        r3_title = QLabel("Idle Reset Threshold")
        r3_descr = QLabel("Idle time required to reset the break timer.")
        r3_descr.setWordWrap(True)
        fading_descr3 = FadingWidget(fade_opacity=0.75, duration=300)
        fading_descr3.box_layout.addWidget(r3_descr)
        r3_info_layout.addWidget(r3_title)
        r3_info_layout.addWidget(fading_descr3)

        self.threshold_spinbox = NoScrollSpinBox()
        self.threshold_spinbox.setRange(1, 60)
        self.threshold_spinbox.setSuffix(" min")
        self.threshold_spinbox.setFixedWidth(115)
        current_threshold = settings.break_idle_threshold
        self.threshold_spinbox.setValue(current_threshold)
        setattr(main_window, "break_idle_threshold", current_threshold)
        self.threshold_spinbox.valueChanged.connect(self.on_threshold_changed)

        r3_layout.addWidget(r3_info)
        r3_layout.addWidget(self.threshold_spinbox, alignment=Qt.AlignmentFlag.AlignRight)
        r3_layout.setStretch(0, 1)
        r3_layout.setStretch(1, 0)
        sub_layout.addWidget(row3)

        sub_layout.addWidget(SeparatorLine(color=cfg.colors["s_sep"][main_window.color_theme]))

        # 4) Next Reminder Progress Sub-Row
        row4 = QWidget()
        r4_layout = QVBoxLayout(row4)
        r4_layout.setContentsMargins(0, 0, 0, 0)
        r4_layout.setSpacing(6)

        r4_header = QWidget()
        r4_header_layout = QHBoxLayout(r4_header)
        r4_header_layout.setContentsMargins(0, 0, 0, 0)
        r4_header_layout.setSpacing(6)

        r4_title = QLabel("Next Reminder")
        self.progress_label = QLabel()
        fading_progress_label = FadingWidget(fade_opacity=0.75, duration=300)
        fading_progress_label.box_layout.addWidget(self.progress_label)

        r4_header_layout.addWidget(r4_title)
        r4_header_layout.addWidget(fading_progress_label, alignment=Qt.AlignmentFlag.AlignRight)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)

        is_dark = "Dark" in main_window.color_theme
        bg_color = "#3c3c3c" if is_dark else "#e5e5e5"
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {bg_color};
                border: none;
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background-color: palette(highlight);
                border-radius: 3px;
            }}
        """)

        r4_layout.addWidget(r4_header)
        r4_layout.addWidget(self.progress_bar)
        sub_layout.addWidget(row4)

        self.content_layout.addWidget(self.sub_options_widget)

        initial_enabled = settings.enable_break_reminders
        self.sub_options_widget.setEnabled(initial_enabled)

        # Timer for updating progress (active only when widget is visible)
        self.update_timer = QTimer(self)
        self.update_timer.setInterval(1000)
        self.update_timer.timeout.connect(self.update_progress)

    def showEvent(self, event):
        super().showEvent(event)
        logger.info("BreakReminderSettingFrame shown, starting update_timer")
        self.update_progress()
        if not self.update_timer.isActive():
            self.update_timer.start()

    def hideEvent(self, event):
        super().hideEvent(event)
        logger.info("BreakReminderSettingFrame hidden, stopping update_timer")
        if self.update_timer.isActive():
            self.update_timer.stop()

    def update_progress(self):
        enabled = getattr(self.main_window, "enable_break_reminders", None)
        if enabled is None and hasattr(self.main_window, "settings"):
            enabled = getattr(self.main_window.settings, "enable_break_reminders", None)
        enabled = bool(enabled)

        interval_min = getattr(self.main_window, "break_notification_interval", cfg.break_notification_interval)
        total_sec = max(1, interval_min * 60)
        self.progress_bar.setRange(0, total_sec)

        if not enabled:
            self.progress_bar.setValue(0)
            self.progress_label.setText("Disabled")
            return

        active_sec = getattr(self.main_window, "time_active", 0)
        current_sec = min(active_sec, total_sec)
        self.progress_bar.setValue(int(current_sec))

        remaining_sec = max(0, total_sec - current_sec)
        rem_min = int(remaining_sec // 60)
        rem_sec = int(remaining_sec % 60)

        if rem_min > 0:
            if rem_sec > 0:
                self.progress_label.setText(f"{rem_min}m {rem_sec:02d}s remaining")
            else:
                self.progress_label.setText(f"{rem_min} min remaining")
        else:
            self.progress_label.setText(f"{rem_sec}s remaining")

    def on_enable_toggled(self, enabled):
        self.sub_options_widget.setEnabled(enabled)
        if not enabled:
            setattr(self.main_window, "time_active", 0)
            setattr(self.main_window, "saved_time", 0)
        self.update_progress()

    def on_interval_changed(self, value):
        get_settings().break_notification_interval = value
        setattr(self.main_window, "break_notification_interval", value)
        logger.info(f"Updated BreakNotificationInterval: {value}")
        self.update_progress()

    def on_threshold_changed(self, value):
        get_settings().break_idle_threshold = value
        setattr(self.main_window, "break_idle_threshold", value)
        logger.info(f"Updated BreakIdleThreshold: {value}")





# MARK: TrayIconSelector
class TrayIconSelector(BaseSettingFrame):
    def __init__(self, main_window):
        super().__init__(title="Tray icon", descr=None)
        self.main_window = main_window

        self.icon_buttons = []
        self.tray_icons = tray_icons

        for icon_name, icon_variants in self.tray_icons.items():
            button = QPushButton()
            button.setStyleSheet("""
                                 padding: 10px 10px;
                                 """)
            button.setIcon(QIcon(icon_variants[self.main_window.theme]))
            button.setCheckable(True)
            button.clicked.connect(lambda checked, 
                                   btn=button, 
                                   name=icon_name: 
                                   self.on_icon_button_clicked(btn, name))
            self.title_layout.addWidget(button)
            self.icon_buttons.append(button)

    # MARK: on_icon_button_clicked()
    def on_icon_button_clicked(self, button, icon_name):
        for btn in self.icon_buttons:
            btn.setChecked(False)
        button.setChecked(True)
        logger.info(f"Selected icon: {icon_name}")

        self.main_window.tray_icon.changeIconName(icon_name)
        get_settings().tray_icon_name = icon_name

    # MARK: select_icon()
    def select_icon(self, icon_name):
        if (icon_name in self.tray_icons):
            for button in self.icon_buttons:
                button.setChecked(False)
            selected_button = next(btn for btn, name in zip(self.icon_buttons, self.tray_icons.keys()) if name == icon_name)
            selected_button.setChecked(True)
            logger.info(f"select_icon: {icon_name}")



# MARK: BaseBrightnessSlidersFrame
class BaseBrightnessSlidersFrame(SettingFrame):
    def __init__(self, 
                 settings_window, 
                 monitors_order, 
                 display_names, 
                 brightness_data=None
                 ):
        super().__init__(settings_window)
        self.settings_window = settings_window

        self.sliders = {}
        self.brightness_data = brightness_data if brightness_data else {serial: 50 for serial in monitors_order}
        
        # init layouts
        # Original:
        # self.setMaximumWidth(600)
        # Width limitation removed: ModernTab container restricts width on the container level

        self.layout_.setContentsMargins(0, 4, 0, 4)
        self.layout_.setSpacing(3)

        self.title_layout.setContentsMargins(5, 0, 5, 0)
        self.title_layout.setSpacing(3)

        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)

        # init sliders
        sliders_container = QHBoxLayout()
        sliders_container.setContentsMargins(9, 0, 9, 0)
        sliders_container.setSpacing(0)

        names_layout = QVBoxLayout()
        sliders_layout = QVBoxLayout()
        sliders_container.addLayout(names_layout)
        sliders_container.addItem(QSpacerItem(6, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        sliders_container.addLayout(sliders_layout)

        self._debounce_timers = {}

        for serial in monitors_order:
            display_name = display_names.get(serial, serial) if isinstance(display_names, dict) else str(serial)
            label = QLabel(f"{display_name}")
            names_layout.addWidget(label)

            slider_layout = QHBoxLayout()
            slider = NoScrollSlider(Qt.Orientation.Horizontal)
            slider.setRange(0, 100)
            initial_val = int(self.brightness_data.get(serial, 50))
            slider.setValue(initial_val)
            self.sliders[serial] = slider

            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(300)
            timer.timeout.connect(lambda s=serial, sl=slider: self.commit_brightness(s, sl.value()))
            self._debounce_timers[serial] = timer

            spacer = QSpacerItem(3, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

            value_label = QLabel(f"{initial_val}")
            value_label.setFixedWidth(19)
            value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            slider.valueChanged.connect(
                lambda val, s=serial, lbl=value_label, sl=slider: self.on_slider_value_changed(s, val, lbl, sl)
            )
            slider.sliderReleased.connect(
                lambda s=serial, sl=slider: self.on_slider_released(s, sl)
            )

            slider_layout.addWidget(slider)
            slider_layout.addItem(spacer)
            slider_layout.addWidget(value_label)
            sliders_layout.addLayout(slider_layout)

        self.content_layout.addLayout(sliders_container)

    def on_slider_value_changed(self, serial, value, label, slider):
        label.setText(f"{value}")
        if slider.isSliderDown():
            # Actively dragging with mouse: update label only, don't spam hardware
            timer = self._debounce_timers.get(serial)
            if timer and timer.isActive():
                timer.stop()
        else:
            # Changed without dragging (e.g. keyboard navigation): debounce commit
            timer = self._debounce_timers.get(serial)
            if timer:
                timer.start(300)

    def on_slider_released(self, serial, slider):
        timer = self._debounce_timers.get(serial)
        if timer and timer.isActive():
            timer.stop()
        self.commit_brightness(serial, slider.value())

    def commit_brightness(self, monitor_id, value):
        if self.brightness_data.get(monitor_id) == int(value):
            return
        self.brightness_data[monitor_id] = int(value)
        self.save_data()

    def update_brightness(self, monitor_id, value):
        self.commit_brightness(monitor_id, value)



# MARK: PopupPositionFrame
class PopupPositionFrame(BaseSettingFrame):
    def __init__(self, main_window):
        super().__init__(title="Popup Position", 
                         descr="Choose which screen corner the brightness popup appears in.")
        self.main_window = main_window

        self.combo = NoScrollComboBox()
        self.combo.addItem("Bottom Right", "bottom_right")
        self.combo.addItem("Top Right", "top_right")
        self.combo.addItem("Bottom Left", "bottom_left")
        self.combo.addItem("Top Left", "top_left")
        # self.combo.setMinimumWidth(180)

        current_pos = getattr(main_window.settings, "popup_position", "bottom_right")
        idx = self.combo.findData(current_pos)
        if idx >= 0:
            self.combo.setCurrentIndex(idx)

        self.combo.currentIndexChanged.connect(self.on_position_changed)
        self.title_layout.addWidget(self.combo, alignment=Qt.AlignmentFlag.AlignRight)

    def on_position_changed(self, index):
        pos = self.combo.currentData()
        logger.info(f"Popup position changed to: {pos}")
        get_settings().set("popup_position", pos)


# MARK: PowerSavingLimitsFrame
class PowerSavingLimitsFrame(SettingFrame):
    def __init__(self, settings_window, monitors_order, display_names):
        super().__init__(settings_window, 
                         title="Monitor Brightness Limits",
                         descr="Set the maximum brightness allowed during Power Saving. Set to 100% for no limit.")
        self.settings_window = settings_window
        self.monitors_order = monitors_order
        self.display_names = display_names
        self.sliders = {}
        self._debounce_timers = {}

        limits_data = self.settings_window.settings.power_saving_limits or {}

        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)

        sliders_container = QHBoxLayout()
        sliders_container.setContentsMargins(9, 4, 9, 8)
        sliders_container.setSpacing(0)

        names_layout = QVBoxLayout()
        sliders_layout = QVBoxLayout()
        sliders_container.addLayout(names_layout)
        sliders_container.addItem(QSpacerItem(6, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        sliders_container.addLayout(sliders_layout)

        for serial in monitors_order:
            label = QLabel(display_names.get(serial, serial))
            names_layout.addWidget(label)

            slider_layout = QHBoxLayout()
            slider = NoScrollSlider(Qt.Orientation.Horizontal)
            slider.setRange(0, 100)
            initial_val = int(limits_data.get(serial, 100))
            slider.setValue(initial_val)
            self.sliders[serial] = slider

            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.setInterval(300)
            timer.timeout.connect(lambda s=serial, sl=slider: self.commit_limit(s, sl.value()))
            self._debounce_timers[serial] = timer

            spacer = QSpacerItem(3, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

            value_label = QLabel("No limit" if initial_val == 100 else f"{initial_val}%")
            value_label.setFixedWidth(55)
            value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            slider.valueChanged.connect(
                lambda val, s=serial, lbl=value_label, sl=slider: self.on_slider_value_changed(s, val, lbl, sl)
            )
            slider.sliderReleased.connect(
                lambda s=serial, sl=slider: self.on_slider_released(s, sl)
            )

            slider_layout.addWidget(slider)
            slider_layout.addItem(spacer)
            slider_layout.addWidget(value_label)
            sliders_layout.addLayout(slider_layout)

        self.content_layout.addLayout(sliders_container)

    def on_slider_value_changed(self, serial, value, label, slider):
        label.setText("No limit" if value == 100 else f"{value}%")
        if slider.isSliderDown():
            # Actively dragging with mouse: update label only, don't spam hardware
            timer = self._debounce_timers.get(serial)
            if timer and timer.isActive():
                timer.stop()
        else:
            # Changed without dragging (e.g. keyboard navigation): debounce commit
            timer = self._debounce_timers.get(serial)
            if timer:
                timer.start(300)

    def on_slider_released(self, serial, slider):
        timer = self._debounce_timers.get(serial)
        if timer and timer.isActive():
            timer.stop()
        self.commit_limit(serial, slider.value())

    def commit_limit(self, serial, value):
        current_limits = dict(self.settings_window.settings.power_saving_limits or {})
        if current_limits.get(serial) == int(value):
            return
        current_limits[serial] = int(value)
        self.settings_window.settings.set("power_saving_limits", current_limits)
        if hasattr(self.settings_window.main_window, "update_power_saving_limits"):
            self.settings_window.main_window.update_power_saving_limits()

    def on_slider_changed(self, serial, value, label):
        label.setText("No limit" if value == 100 else f"{value}%")
        self.commit_limit(serial, value)


# MARK: TimeAdjustmentFrame
class TimeAdjustmentFrame(BaseBrightnessSlidersFrame):
    def __init__(self, 
                 settings_window, 
                 monitors_order, 
                 display_names, 
                 time_str=None, 
                 brightness_data=None):
        super().__init__(settings_window, 
                         monitors_order, 
                         display_names, 
                         brightness_data)

        self.time_edit = NoScrollTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm")
        if time_str:
            self.time_edit.setTime(QTime.fromString(time_str, 'HH:mm'))
        else:
            self.time_edit.setTime(QTime.fromString("12:30", 'HH:mm'))
            # self.time_edit.setTime(self.time_edit.time().currentTime())

        self._time_debounce_timer = QTimer(self)
        self._time_debounce_timer.setSingleShot(True)
        self._time_debounce_timer.setInterval(300)
        self._time_debounce_timer.timeout.connect(self.save_data)
        self.time_edit.timeChanged.connect(lambda: self._time_debounce_timer.start(300))

        self.title_layout.addWidget(self.time_edit)

        self.delete_button = QPushButton("Remove time")
        self.delete_button.setStyleSheet("padding: 4px 10px;")
        self.delete_button.clicked.connect(self.delete_frame)
        self.title_layout.addWidget(self.delete_button)
        self.title_layout.addStretch() # Add stretch to push widgets to the left

    def save_data(self): # using in BaseBrightnessSlidersFrame
        self.settings_window.save_adjustment_data()

    def update_time(self):
        if hasattr(self, "_time_debounce_timer") and self._time_debounce_timer.isActive():
            self._time_debounce_timer.stop()
        self.save_data()

    def delete_frame(self):
        if hasattr(self, "_time_debounce_timer") and self._time_debounce_timer.isActive():
            self._time_debounce_timer.stop()
        for timer in self._debounce_timers.values():
            if timer.isActive():
                timer.stop()
        self.settings_window.time_adjustment_frames.remove(self)
        self.deleteLater()
        self.save_data()

    def get_data(self):
        return {
            "time": self.time_edit.time().toString('HH:mm'),
            "brightness_data": self.brightness_data
        }

    # def adjust_all_sliders(self, event):
    #     delta = event.angleDelta().y() // 120  # Each scroll step is 120 units
    #     for slider in self.sliders.values():
    #         new_value = max(0, min(100, slider.value() + delta))
    #         slider.setValue(new_value)



# MARK: ProfileFrame
class ProfileFrame(BaseBrightnessSlidersFrame):
    def __init__(self, 
                 settings_window, 
                 monitors_order, 
                 display_names, 
                 process=None, 
                 brightness_data=None,
                 enabled=True
                 ):
        super().__init__(settings_window, 
                         monitors_order, 
                         display_names, 
                         brightness_data)

        self.toggle_bth = BaseToggleButton(
            initial_state=enabled,
            callback=self.on_toggle_state
        )
        self.title_layout.addWidget(self.toggle_bth)

        self.entry = QLineEdit()
        self.entry.setPlaceholderText("path/to/app.exe")
        if process:
            self.entry.setText(process)
        self.entry.textChanged.connect(self.on_path_change)
        self.title_layout.addWidget(self.entry)

        self.select_button = QPushButton("Select")
        self.select_button.setStyleSheet("padding: 4px 10px;")
        self.select_button.clicked.connect(self.choose_exe_dialog)
        self.title_layout.addWidget(self.select_button)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setStyleSheet("padding: 4px 10px;")
        self.delete_button.clicked.connect(self.delete_frame)
        self.title_layout.addWidget(self.delete_button)

        self.update_ui_state(enabled)

    def on_toggle_state(self, checked):
        self.update_ui_state(checked)
        self.save_data()

    def update_ui_state(self, enabled):
        for slider in self.sliders.values():
            slider.setEnabled(enabled)

    def save_data(self): # using in BaseBrightnessSlidersFrame
        self.settings_window.save_profiles_data()

    def on_path_change(self, text):
        self.save_data()

    def delete_frame(self):
        self.settings_window.profiles_frames.remove(self)
        self.deleteLater()
        self.save_data()

    def get_data(self):
        return {
            "path": self.entry.text(),
            "enabled": self.toggle_bth.isChecked(),
            "brightness_data": self.brightness_data
        }

    def choose_exe_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select .exe file", "", "EXE Files (*.exe);;All Files (*)"
        )
        if file_path:
            self.entry.setText(file_path)


# MARK: IgnoredProcessRow
class IgnoredProcessRow(QWidget):
    def __init__(self, settings_window, pattern: str):
        super().__init__()
        self.settings_window = settings_window
        self.pattern = pattern

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)

        self.entry = QLineEdit(pattern)
        self.entry.setReadOnly(True)
        layout.addWidget(self.entry, stretch=1)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setStyleSheet("padding: 4px 10px;")
        self.delete_button.clicked.connect(lambda: self.settings_window.remove_ignored_process(self.pattern))
        layout.addWidget(self.delete_button)



