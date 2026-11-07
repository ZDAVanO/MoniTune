from PySide6.QtWidgets import (
    QWidget, 
    QVBoxLayout, 
    QTabWidget, 
    QLabel, 
    QPushButton, 
    QHBoxLayout, 
    QComboBox, 
    QFrame, 
    QCheckBox, 
    QScrollArea, 
    QLineEdit, 
    QListWidget, 
    QListWidgetItem, 
    QTimeEdit, 
    QSizePolicy,
    QSpacerItem,
    QMessageBox,
    QFileDialog,
    QApplication,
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

from custom_widgets import (
    NoScrollSlider,
    SeparatorLine,
    FadingWidget,
)

from services.settings_manager import get_settings
from utils.monitor_utils import (
    get_monitors, 
)
from utils.utils import (
    check_github_update_available,
)
import config as cfg
import resources_rc
from config import tray_icons

from pathlib import Path

import time

import logging
logger = logging.getLogger(__name__)



from custom_widgets.settings_frames import (
    BaseSettingFrame,
    SettingFrame,
    BaseToggleButton,
    SettingToggleButton,
    SettingToggleFrame,
    SettingButtonFrame,
    BreakReminderSettingFrame,
    TrayIconSelector,
    BaseBrightnessSlidersFrame,
    PopupPositionFrame,
    PowerSavingLimitsFrame,
    TimeAdjustmentFrame,
    ProfileFrame,
    IgnoredProcessRow,
)

# MARK: ScrollableTab
class ScrollableTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # self.setStyleSheet("background-color: red;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area = QScrollArea()
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setWidgetResizable(True)

        container = QWidget()
        # container.setStyleSheet("background-color: blue;")
        self.layout_ = QVBoxLayout(container)
        self.layout_.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_area.setWidget(container)
        layout.addWidget(scroll_area)



# MARK: SettingsWindow
class SettingsWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        
        self.main_window = main_window
        self.settings = get_settings()
        self.theme = self.main_window.theme
        self.color_theme = self.main_window.color_theme

        self.setWindowTitle(f"{cfg.app_name} Settings")
        self.setWindowIcon(QIcon(cfg.icons["monitune"]["Light"]))
        
        self.resize(520, 620)
        self.setMinimumWidth(520)
        self.setMinimumHeight(400)

        settings_layout = QVBoxLayout(self)
        settings_layout.setContentsMargins(0, 0, 0, 0)

        self.tab_widget = QTabWidget()
        # self.tab_widget.setDocumentMode(True)
        # self.tab_widget.setStyleSheet(f"""
        #                               QTabWidget::pane {{
        #                                     background-color: transparent;
        #                                 }}
        #                               """)

        self.selected_tab = 0  # Variable to store the selected tab index
        self.tab_widget.currentChanged.connect(self.on_tab_change)
        settings_layout.addWidget(self.tab_widget)

        # variables
        self.time_adjustment_data = {}  # Dictionary to store time and brightness data
        self.time_adjustment_frames = []  # List to store TimeAdjustmentFrame instances
        # print("self.time_adjustment_data", self.time_adjustment_data)

        self.profiles_data = {}
        self.profiles_frames = []
        self.ap_timer = None
        
        # self.serial_list = []

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

    # MARK: showEvent()
    def showEvent(self, event):
        logger.info("Settings window opened")
        # self.update_tab_widget()
        QTimer.singleShot(0, self.update_tab_widget)
        super().showEvent(event)

        if self.ap_timer and (not self.ap_timer.isActive()):
            self.ap_timer.start(1000)
            logger.info("ap_timer started")

    # MARK: closeEvent()
    def closeEvent(self, event):
        logger.info("Settings window closed and unloaded")

        if self.ap_timer and self.ap_timer.isActive():
            self.ap_timer.stop()
            logger.info("ap_timer stopped")

        if self.main_window:
            self.main_window.settings_window = None

        super().closeEvent(event)

    # MARK: hideEvent()
    def hideEvent(self, event):
        super().hideEvent(event)
        logger.info("Settings window hidden")

        if self.ap_timer:
            self.ap_timer.stop()
            logger.info("ap_timer stopped")



    # MARK: save_adjustment_data()
    def save_adjustment_data(self):

        self.time_adjustment_data = {
            frame.get_data()["time"]: frame.get_data()["brightness_data"]
            for frame in self.time_adjustment_frames
        } # filter duplicates

        # Sort the time adjustment data by time
        sorted_time_adjustment_data = dict(sorted(self.time_adjustment_data.items()))

        logger.info(f"Collected time adjustment data: {sorted_time_adjustment_data}")
        self.settings.set("time_adjustment_data", sorted_time_adjustment_data, force=True)

        if hasattr(self.main_window, "update_time_adjustment"):
            self.main_window.update_time_adjustment()
        elif hasattr(self.main_window, "execute_recent_task") and getattr(self.settings, "enable_time_adjustment", False):
            self.main_window.execute_recent_task()


    # MARK: save_profiles_data()
    def save_profiles_data(self):
        self.profiles_data = {}
        for frame in self.profiles_frames:
            data = frame.get_data()
            path = data["path"]
            brightness_data = data["brightness_data"]
            enabled = data.get("enabled", True)
            if path != "":
                resolved_path = str(Path(path).resolve())
            else:
                resolved_path = ""
            self.profiles_data[resolved_path] = {
                "enabled": enabled,
                "brightness_data": brightness_data
            }

        logger.info(f"Collected profiles data: {self.profiles_data}")
        self.settings.profiles_data = self.profiles_data

    # MARK: Ignored processes helpers
    def add_ignored_process(self, pattern: str):
        if not pattern:
            return
        cleaned = pattern.strip().strip('"').strip("'")
        if not cleaned:
            return
        current = list(self.settings.ignored_processes)
        if any(p.lower() == cleaned.lower() for p in current):
            logger.info(f"Process already in ignored list: {cleaned}")
            return
        current.append(cleaned)
        self.settings.ignored_processes = current
        self.populate_ignored_processes()

    def remove_ignored_process(self, pattern: str):
        cleaned = pattern.strip().strip('"').strip("'")
        current = [p for p in self.settings.ignored_processes if p.lower() != cleaned.lower()]
        self.settings.ignored_processes = current
        self.populate_ignored_processes()

    def populate_ignored_processes(self):
        if not hasattr(self, "ignored_list_layout"):
            return
        while self.ignored_list_layout.count():
            item = self.ignored_list_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        for pattern in self.settings.ignored_processes:
            row = IgnoredProcessRow(self, pattern)
            self.ignored_list_layout.addWidget(row)



    # MARK: show_main_window()
    def show_main_window(self):
        QTimer.singleShot(400, self.main_window.show)


    # Mark: on_tab_change()
    def on_tab_change(self, index):
        logger.debug(f"on_tab_change index: {index}")
        self.selected_tab = index


    # MARK: update_tab_widget()
    def update_tab_widget(self, force=False):
        start_time = time.time()
        
        monitors_info = get_monitors()

        # # prevent unnecessary updates
        # serial_list = [monitor.serial for monitor in monitors_info]
        # if (serial_list == self.serial_list) and (not force):
        #     logger.info("Monitors info not changed")
        #     return
        # self.serial_list = serial_list


        self.tab_widget.blockSignals(True)
        # Clear old widgets
        # print("Clearing tabs : ", self.tab_widget.count())
        while self.tab_widget.count(): # num of tabs
            self.tab_widget.removeTab(0) # remove the first tab

        self.time_adjustment_frames = [] # clear the list of frames
        self.profiles_frames = [] # clear the list of frames


        # hidden_displays = reg_read_list(cfg.REGISTRY_PATH, "HiddenDisplays")
        # # Exclude monitors that are in self.hidden_displays
        # monitors_info = [monitor for monitor in monitors_info if monitor.serial not in hidden_displays]

        # Створюємо словник, де ключ — серійний номер
        monitors_dict = {monitor.serial: monitor for monitor in monitors_info}
        reg_order = self.settings.monitors_order
        # Сортуємо список моніторів відповідно до порядку з реєстру
        monitors_order = [serial for serial in reg_order if serial in monitors_dict]
        # Додаємо монітори, яких немає в реєстрі, в кінець списку
        monitors_order += [monitor.serial for monitor in monitors_info if monitor.serial not in monitors_order]
        custom_monitor_names = self.settings.custom_monitor_names

        display_names = {}
        short_display_names = {}
        for monitor in monitors_info:
            serial = monitor.serial
            if serial in custom_monitor_names:
                display_names[serial] = f"{custom_monitor_names[serial]} ({monitor.display_name})"
                short_display_names[serial] = custom_monitor_names[serial]
            else:
                display_names[serial] = monitor.display_name
                short_display_names[serial] = monitor.display_name


        # MARK: General Tab
        general_tab = ScrollableTab()
        self.tab_widget.addTab(general_tab, "General")
        
        general_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window, 
                                                           title="Launch on startup",
                                                           descr=None, # tool_tip="Launch MoniTune on Windows startup"
                                                           setting_name="launch_on_startup", 
                                                           reg_setting_name="LaunchOnStartup",
                                                           callback=self.main_window.update_autostart))

        general_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window, 
                                                           title="Rounded Corners",
                                                           descr="Enable rounded corners for the main window.",
                                                           setting_name="enable_rounded_corners", 
                                                           reg_setting_name="EnableRoundedCorners",
                                                           callback=self.main_window.update_central_widget))
        
        general_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window,
                                                           title="Show Resolutions",
                                                           descr="Show resolution selector for each monitor.",
                                                           setting_name="show_resolution",
                                                           reg_setting_name="ShowResolution"))

        general_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window, 
                                                           title="Fusion Theme [Experimental]",
                                                           descr="Enable Fusion theme. Requires app restart.",
                                                           setting_name="enable_fusion_theme", 
                                                           reg_setting_name="EnableFusionTheme",
                                                           callback=None,
                                                           after_restart=True))

        general_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window, 
                                                           title="Enable Logging",
                                                           descr="Save application logs to MoniTune.log file.",
                                                           setting_name="enable_logging", 
                                                           reg_setting_name="EnableLogging",
                                                           callback=self.main_window.update_logging))

        general_tab.layout_.addWidget(BreakReminderSettingFrame(self.main_window))

        

        tray_icon_selector = TrayIconSelector(self.main_window)
        tray_icon = self.settings.tray_icon
        logger.info(f"tray_icon: {tray_icon}")
        tray_icon_selector.select_icon(tray_icon)
        general_tab.layout_.addWidget(tray_icon_selector)


        # MARK: Hide Displays
        hidden_displays = self.settings.hidden_displays
        logger.info(f"Hidden displays (settings): {hidden_displays}")

        def update_hidden_displays(monitor_id, state):
            if state == 2: # 2 - checked
                # if monitor_id not in hidden_displays:
                #     hidden_displays.append(monitor_id)
                if monitor_id in hidden_displays:
                    hidden_displays.remove(monitor_id)
            else: # 0 - unchecked
                # if monitor_id in hidden_displays:
                #     hidden_displays.remove(monitor_id)
                if monitor_id not in hidden_displays:
                    hidden_displays.append(monitor_id)
            self.settings.hidden_displays = hidden_displays
            logger.info(f"Updated hidden displays: {hidden_displays}")

        hide_displays_frame = SettingFrame(self, "Hide Displays")
        for serial in monitors_order:
            checkbox = QCheckBox(display_names[serial])
            checkbox.setChecked(serial not in hidden_displays)
            checkbox.stateChanged.connect(lambda state, s=serial: update_hidden_displays(s, state))
            hide_displays_frame.content_layout.addWidget(checkbox)
        general_tab.layout_.addWidget(hide_displays_frame)



        # MARK: Rename Monitors
        def save_name(monitor_id, new_name):
            if 0 < len(new_name) <= 50:
                custom_monitor_names[monitor_id] = new_name
            elif len(new_name) == 0:
                custom_monitor_names.pop(monitor_id, None)
            logger.info(f"Updated names: {custom_monitor_names}")
            # # self.show_main_window()
            self.settings.custom_monitor_names = custom_monitor_names

        rename_monitors_frame = SettingFrame(self, "Rename Monitors")
        for serial in monitors_order:
            row_frame = QWidget()
            row_layout = QHBoxLayout(row_frame)
            # row_frame.setStyleSheet("background-color: red")
            row_layout.setContentsMargins(0, 0, 0, 0)

            icon = QLabel()
            icon.setPixmap(QIcon(cfg.icons["monitor"][self.theme]).pixmap(22, 22))
            row_layout.addWidget(icon)

            label = QLabel(f"{monitors_dict[serial].display_name}")
            # label.setStyleSheet("background-color: red")
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            row_layout.addWidget(label)

            entry = QLineEdit()
            entry.setStyleSheet("padding: 4px 4px;")
            entry.setPlaceholderText("Enter new name")
            entry.setMaxLength(25)
            placeholder = custom_monitor_names.get(serial, "")
            entry.setText(placeholder)
            entry.textChanged.connect(lambda text, serial=serial: save_name(serial, text))
            row_layout.addWidget(entry)

            row_layout.setStretch(0, 0)  # icon – only as much space as needed
            row_layout.setStretch(1, 1)  # label – 50% of the remaining space
            row_layout.setStretch(2, 1)  # entry – 50% of the remaining space

            rename_monitors_frame.content_layout.addWidget(row_frame)
        general_tab.layout_.addWidget(rename_monitors_frame)



        # MARK: Reorder Monitors
        def save_order():
            monitors_order = [list_widget.item(i).data(Qt.ItemDataRole.UserRole) for i in range(list_widget.count())]
            logger.info(f"New monitors_order: {monitors_order}")
            self.settings.monitors_order = monitors_order
            # self.show_main_window()

        reorder_monitors_frame = SettingFrame(self, "Reorder Monitors")
        reorder_monitors_frame.content_layout.setContentsMargins(1, 0, 1, 3)
        reorder_monitors_frame.content_layout.setSpacing(0)

        list_widget = QListWidget()
        list_widget.setFrameShape(QFrame.Shape.NoFrame)
        list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        item_height = 36
        list_widget.setFixedHeight(len(monitors_order) * item_height)
        list_widget.setStyleSheet("""
                                  QListWidget {
                                      background: transparent;
                                  }
                                  QListWidget::item {
                                      padding: 0px;
                                      border: none;
                                  }
                                  """)
        list_widget.setDragDropMode(QListWidget.DragDropMode.InternalMove)  # allow drag-and-drop
        list_widget.model().rowsMoved.connect(save_order)
        
        # monitors_order = [1, 2, 3]
        for serial in monitors_order:
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, serial)

            widget = QWidget()
            widget.setFixedHeight(item_height)
            layout = QHBoxLayout(widget)
            # layout.setContentsMargins(2, 0, 2, 0)
            # layout.setContentsMargins(0, 0, 0, 0)
            layout.setContentsMargins(8, 0, 8, 0)

            icon = QLabel()
            icon.setPixmap(QIcon(cfg.icons["monitor"][self.theme]).pixmap(22, 22))
            icon.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            layout.addWidget(icon)

            label = QLabel(display_names[serial])
            # label = QLabel(f"Monitor {serial}")
            layout.addWidget(label)

            item.setSizeHint(QSize(0, item_height))
            list_widget.addItem(item)
            list_widget.setItemWidget(item, widget)

        reorder_monitors_frame.content_layout.addWidget(list_widget)
        general_tab.layout_.addWidget(reorder_monitors_frame)



        # MARK: Reset Settings
        def confirm_and_delete():
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.NoIcon)  # Без іконки
            msg_box.setWindowTitle("Confirm Reset")
            msg_box.setText("Are you sure you want to reset settings?\n"
                            "This action cannot be undone.\n\n"
                            "Changes will take effect after restarting the application.")
            msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)

            reply = msg_box.exec()
            if reply == QMessageBox.StandardButton.Yes:
                self.settings.reset_to_defaults()

        reset_settings_frame = SettingButtonFrame(title="Reset settings",
                                                  descr="Hit this button to clear config.",
                                                  button_text="Reset Settings",
                                                  callback=confirm_and_delete)
        general_tab.layout_.addWidget(reset_settings_frame)



        # MARK: Refresh Rates Tab
        refresh_rate_tab = ScrollableTab()
        self.tab_widget.addTab(refresh_rate_tab, "Refresh Rate")

        refresh_rate_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window,
                                                                title="Show Refresh Rates",
                                                                descr="Show buttons to change refresh rate of monitors.",
                                                                setting_name="show_refresh_rates",
                                                                reg_setting_name="ShowRefreshRates"))


        # MARK: Exclude Refresh Rates
        excluded_rates = self.settings.excluded_rates
        logger.info(f"Excluded refresh rates: {excluded_rates}")

        # Function to update the excluded list
        def update_excluded_rates(state, rate, serial):
            logger.info(f"state: {state}, rate: {rate}, ")

            # Ensure the serial key exists
            if serial not in excluded_rates:
                excluded_rates[serial] = []

            if state == 2: # If the switch is on
                if rate in excluded_rates[serial]:
                    excluded_rates[serial].remove(rate)
            else:  # If the switch is off
                if rate not in excluded_rates[serial]:
                    excluded_rates[serial].append(rate)

            self.settings.excluded_rates = excluded_rates
            logger.info(f"Updated excluded list: {excluded_rates}")

        exclude_rr_frame = SettingFrame(self, "Exclude Refresh Rates")

        # for monitor in monitors_info:
        for serial in monitors_order:
            monitor = monitors_dict[serial]
            available_rates = sorted(set(monitor.available_refresh_rates))

            exclude_rr_monitor_frame = SettingFrame(self)
            # exclude_rr_monitor_frame.title_layout.setSpacing(6)

            icon = QLabel()
            icon.setPixmap(QIcon(cfg.icons["monitor"][self.theme]).pixmap(22, 22))
            exclude_rr_monitor_frame.title_layout.addWidget(icon)

            rr_label = QLabel(display_names[serial])
            exclude_rr_monitor_frame.title_layout.addWidget(rr_label)
            exclude_rr_monitor_frame.title_layout.addStretch()  # push the label to the left

            for rate in available_rates:
                rate_checkbox = QCheckBox(f"{rate} Hz")
                exclude_rr_monitor_frame.content_layout.addWidget(rate_checkbox)

                if serial in excluded_rates:
                    if rate not in excluded_rates[serial]:
                        rate_checkbox.setChecked(True)
                else:
                    rate_checkbox.setChecked(True)
                
                rate_checkbox.stateChanged.connect(lambda state, 
                                                   rate=rate, 
                                                   ms=serial: 
                                                   update_excluded_rates(state, rate, ms))
                
            exclude_rr_frame.content_layout.addWidget(exclude_rr_monitor_frame)

        refresh_rate_tab.layout_.addWidget(exclude_rr_frame)



        # MARK: Brightness Tab
        brightness_tab = ScrollableTab()
        self.tab_widget.addTab(brightness_tab, "Brightness")

        brightness_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window,
                                                              title="Restore Last Brightness",
                                                              descr="Restore the last brightness level when window opens.",
                                                              setting_name="restore_last_brightness",
                                                              reg_setting_name="RestoreLastBrightness"))
        
        # MARK: Popup Frame
        popup_frame = SettingFrame(settings_window=self, 
                                   title="Show Popup on background change", 
                                   descr="Show app window when brightness changing in background.")

        skip_popup_frame = SettingToggleFrame(main_window=self.main_window,
                                              title="Skip Popup if brightness unchanged",
                                              descr="Do not show popup if monitors already match the target brightness.",
                                              setting_name="skip_popup_if_unchanged",
                                              reg_setting_name="SkipPopupIfUnchanged")

        position_frame = PopupPositionFrame(main_window=self.main_window)

        def on_popup_toggled(checked):
            skip_popup_frame.setEnabled(checked)
            position_frame.setEnabled(checked)

        popup_toggle = SettingToggleButton(self.main_window,
                                           tool_tip="Show app window when brightness changing in background.",
                                           setting_name="show_brightness_popup",
                                           reg_setting_name="ShowBrightnessPopup",
                                           callback=on_popup_toggled)
        popup_frame.title_layout.addWidget(popup_toggle, alignment=Qt.AlignmentFlag.AlignRight)

        skip_popup_frame.setEnabled(self.settings.show_brightness_popup)
        position_frame.setEnabled(self.settings.show_brightness_popup)
        popup_frame.content_layout.addWidget(skip_popup_frame)
        popup_frame.content_layout.addWidget(position_frame)
        brightness_tab.layout_.addWidget(popup_frame)



        # MARK: Time adjustment Frame
        time_adjustment_frame = SettingFrame(settings_window=self, 
                                             title="Time Adjustment", 
                                             descr="Automatically set your monitors to a specific brightness level at a desired time.")

        time_adjustment_toggle = SettingToggleButton(self.main_window,
                                                     "Automatically adjust brightness depending on the time.",
                                                     "enable_time_adjustment",
                                                     "EnableTimeAdjustment",
                                                     callback=self.main_window.execute_recent_task
                                                     )
        time_adjustment_frame.title_layout.addWidget(time_adjustment_toggle)

        time_adjustment_frame.content_layout.addWidget(SettingToggleFrame(main_window=self.main_window,
                                                                     title="Check at app startup",
                                                                     descr=f"Adjust the brightness to match the most relevant time when {cfg.app_name} starts.",
                                                                     setting_name="time_adjustment_startup",
                                                                     reg_setting_name="TimeAdjustmentStartup"))

        def add_time_adjustment_frame(time_str=None, brightness_data=None, highlight=False):
            # print("Adding time adjustment frame")
            frame = TimeAdjustmentFrame(self, monitors_order, display_names, time_str, brightness_data)
            self.time_adjustment_frames.append(frame)
            scroll_layout.insertWidget(1, frame) # Add to the top of the scroll area
            # Highlight the newly added frame
            if highlight:
                frame.highlight_frame()

        add_frame_btn = QPushButton("Add a time")
        add_frame_btn.setStyleSheet("padding: 5px 15px;")
        add_frame_btn.clicked.connect(lambda: (add_time_adjustment_frame(highlight=True), 
                                               self.save_adjustment_data()))

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        # scroll_layout.setSpacing(0)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        scroll_layout.addWidget(add_frame_btn)

        time_adjustment_frame.content_layout.addWidget(scroll_content)
        brightness_tab.layout_.addWidget(time_adjustment_frame)

        # Restore TimeAdjustmentFrame widgets from settings
        saved_data = self.settings.time_adjustment_data
        # print("Saved data:", saved_data)
        for time_str, brightness_data in reversed(saved_data.items()):
            # print(f"Adding frame with time: {time_str}, brightness: {brightness_data}")
            add_time_adjustment_frame(time_str, brightness_data)



        # MARK: Power Saving Tab
        power_saving_tab = ScrollableTab()
        self.tab_widget.addTab(power_saving_tab, "Power Saving")

        power_saving_frame = SettingFrame(
            settings_window=self,
            title="Enable Power Saving Limits",
            descr="Limit maximum brightness on configured monitors when power saving is active."
        )

        sync_windows_frame = SettingToggleFrame(
            main_window=self.main_window,
            title="Follow Windows Energy Saver",
            descr="Automatically activate power saving limits when Windows Energy Saver turns on, and deactivate when it turns off.",
            setting_name="sync_windows_energy_saver",
            reg_setting_name="SyncWindowsEnergySaver",
            callback=self.main_window.on_sync_windows_energy_saver_toggled
        )

        limits_frame = PowerSavingLimitsFrame(
            self, monitors_order, display_names
        )

        def on_limits_enabled(checked):
            sync_windows_frame.setEnabled(checked)
            limits_frame.setEnabled(checked)
            self.main_window.on_power_saving_enabled_toggled(checked)

        power_saving_toggle = SettingToggleButton(
            main_window=self.main_window,
            tool_tip="Enable or disable power saving brightness limits.",
            setting_name="enable_power_saving_limits",
            reg_setting_name="EnablePowerSavingLimits",
            callback=on_limits_enabled
        )
        power_saving_frame.title_layout.addWidget(power_saving_toggle, alignment=Qt.AlignmentFlag.AlignRight)

        sync_windows_frame.setEnabled(self.settings.enable_power_saving_limits)
        limits_frame.setEnabled(self.settings.enable_power_saving_limits)

        power_saving_frame.content_layout.addWidget(sync_windows_frame)
        power_saving_frame.content_layout.addWidget(limits_frame)

        power_saving_tab.layout_.addWidget(power_saving_frame)

        # MARK: Profiles Tab
        profiles_tab = ScrollableTab()
        self.tab_widget.addTab(profiles_tab, "Profiles")

        profiles_frame = SettingFrame(self, "Profiles", "Automatically adjust brightness depending on the focused app.")
        profiles_toggle = SettingToggleButton(self.main_window,
                                       "Automatically adjust brightness depending on the focused app.",
                                       "enable_profiles",
                                       "EnableProfiles",
                                       callback=self.main_window.toggle_process_listener
                                       )
        # profiles_frame.title_layout.addStretch()
        profiles_frame.title_layout.addWidget(profiles_toggle)


        def add_profile_frame(path=None, brightness_data=None, highlight=False, enabled=True):
            frame = ProfileFrame(self, monitors_order, display_names, path, brightness_data, enabled=enabled)
            self.profiles_frames.append(frame)
            center_layout.insertWidget(1, frame) # Add to the top
            # Highlight the newly added frame
            if highlight:
                frame.highlight_frame()

        def update_ap_line_edit():
            path = self.main_window.active_process
            if path == self.main_window.exe_path:
                logger.debug(f"update_ap_line_edit MoniTune is active ({path})")
                return
            logger.debug(f"update_ap_line_edit: {path}")
            ap_line_edit.setText(path)

        # active process frame
        ap_frame = QFrame(frameShape=QFrame.Shape.StyledPanel)
        ap_frame_layout = QHBoxLayout(ap_frame)

        ap_frame_label = QLabel("Active app:")
        ap_frame_layout.addWidget(ap_frame_label)

        ap_line_edit = QLineEdit()
        ap_frame_layout.addWidget(ap_line_edit, stretch=1)

        ap_copy_btn = QPushButton("Copy")
        ap_copy_btn.setStyleSheet("padding: 4px 10px;")
        ap_copy_btn.clicked.connect(lambda: QApplication.clipboard().setText(ap_line_edit.text()))
        ap_frame_layout.addWidget(ap_copy_btn)

        ap_add_btn = QPushButton("Add")
        ap_add_btn.setStyleSheet("padding: 4px 10px;")
        ap_add_btn.clicked.connect(lambda: (add_profile_frame(path=ap_line_edit.text(), highlight=True), 
                                            self.save_profiles_data()))
        ap_frame_layout.addWidget(ap_add_btn)
        ap_ignore_btn = QPushButton("Ignore")
        ap_ignore_btn.setStyleSheet("padding: 4px 10px;")
        ap_ignore_btn.setToolTip("Add the active app to the ignored processes list")
        ap_ignore_btn.clicked.connect(lambda: self.add_ignored_process(ap_line_edit.text()))
        ap_frame_layout.addWidget(ap_ignore_btn)

        self.ap_timer = QTimer()
        self.ap_timer.timeout.connect(update_ap_line_edit)
        self.ap_timer.start(1000)

        profiles_frame.content_layout.addWidget(ap_frame)

        # Debounce / Switch delay row
        delay_row = QFrame(frameShape=QFrame.Shape.StyledPanel)
        delay_layout = QHBoxLayout(delay_row)
        delay_label = QLabel("Switch delay:")
        delay_layout.addWidget(delay_label)
        delay_layout.addStretch()

        delay_spinbox = QSpinBox()
        delay_spinbox.setRange(0, 2000)
        delay_spinbox.setSingleStep(50)
        delay_spinbox.setSuffix(" ms")
        delay_spinbox.setFixedWidth(100)
        delay_spinbox.setValue(self.settings.profile_switch_delay_ms)
        delay_spinbox.setToolTip("Wait time before applying profile or restoring brightness on window focus change.\nPrevents flicker when Alt-Tabbing rapidly or clicking the taskbar/tray.")
        delay_spinbox.valueChanged.connect(lambda val: setattr(self.settings, "profile_switch_delay_ms", val))
        delay_layout.addWidget(delay_spinbox)

        profiles_frame.content_layout.addWidget(delay_row)

        # Profile path matching guide / examples
        hint_frame = QWidget()
        hint_layout = QVBoxLayout(hint_frame)
        hint_layout.setContentsMargins(4, 2, 4, 4)
        hint_label = QLabel(
            "<b>Path matching examples:</b><br>"
            "• <b>Exact executable:</b> <code>C:\\Games\\Cyberpunk 2077\\bin\\x64\\Cyberpunk2077.exe</code><br>"
            "• <b>Folder for all games inside:</b> <code>D:\\Games</code> or <code>C:\\SteamLibrary\\steamapps\\common</code><br>"
            "• <b>Priority:</b> More specific (deeper) folder paths always win over general parent directories."
        )
        hint_label.setWordWrap(True)
        fading_hint = FadingWidget(fade_opacity=0.75, duration=300)
        fading_hint.box_layout.addWidget(hint_label)
        hint_layout.addWidget(fading_hint)
        profiles_frame.content_layout.addWidget(hint_frame)

        # profiles frames
        add_frame_btn = QPushButton("Add profile")
        add_frame_btn.setStyleSheet("padding: 5px 15px;")
        add_frame_btn.clicked.connect(lambda: (add_profile_frame(highlight=True), 
                                               self.save_profiles_data()))

        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        # scroll_layout.setSpacing(0)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        center_layout.addWidget(add_frame_btn)

        profiles_frame.content_layout.addWidget(center_widget)

        # Restore ProfileFrame widgets from settings
        profiles_data = self.settings.profiles_data
        for path, raw_data in reversed(profiles_data.items()):
            if isinstance(raw_data, dict) and "brightness_data" in raw_data:
                enabled = raw_data.get("enabled", True)
                brightness_data = raw_data.get("brightness_data", {})
            else:
                enabled = True
                brightness_data = raw_data
            add_profile_frame(path, brightness_data, enabled=enabled)

        profiles_tab.layout_.addWidget(profiles_frame)

        # MARK: Ignored Processes Frame
        ignored_frame = SettingFrame(
            self,
            "Ignored Processes",
            "Processes that won't deactivate the active profile when focused (e.g. tray apps, overlays, volume mixers)."
        )

        add_ignored_row = QWidget()
        add_ignored_layout = QHBoxLayout(add_ignored_row)
        add_ignored_layout.setContentsMargins(0, 0, 0, 0)

        ignored_input = QLineEdit()
        ignored_input.setPlaceholderText("e.g. EarTrumpet.exe, C:\\Path\\App.exe, or folder")
        add_ignored_layout.addWidget(ignored_input, stretch=1)

        def choose_ignored_exe():
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select executable to ignore", "", "EXE Files (*.exe);;All Files (*)"
            )
            if file_path:
                ignored_input.setText(file_path)

        ignored_select_btn = QPushButton("Select")
        ignored_select_btn.setStyleSheet("padding: 4px 10px;")
        ignored_select_btn.clicked.connect(choose_ignored_exe)
        add_ignored_layout.addWidget(ignored_select_btn)

        def on_add_ignored():
            text = ignored_input.text()
            if text:
                self.add_ignored_process(text)
                ignored_input.clear()

        ignored_add_btn = QPushButton("Add")
        ignored_add_btn.setStyleSheet("padding: 4px 10px;")
        ignored_add_btn.clicked.connect(on_add_ignored)
        add_ignored_layout.addWidget(ignored_add_btn)

        ignored_frame.content_layout.addWidget(add_ignored_row)

        ignored_list_container = QWidget()
        self.ignored_list_layout = QVBoxLayout(ignored_list_container)
        self.ignored_list_layout.setContentsMargins(0, 0, 0, 0)
        ignored_frame.content_layout.addWidget(ignored_list_container)

        self.populate_ignored_processes()

        profiles_tab.layout_.addWidget(ignored_frame)



        # MARK: DDC/CI Tab
        dcc_ci_tab = ScrollableTab()
        self.tab_widget.addTab(dcc_ci_tab, "DDC/CI")

        dcc_ci_tab.layout_.addWidget(SettingToggleFrame(main_window=self.main_window,
                                                          title="Show Contrast Sliders [Experimental]",
                                                          descr=None, # tool_tip="Show sliders to change contrast"
                                                          setting_name="show_contrast_sliders",
                                                          reg_setting_name="ShowContrastSliders"))



        # MARK: About Tab
        about_tab = ScrollableTab()
        self.tab_widget.addTab(about_tab, "About")

        def check_update():
            # update_available, latest_version = self.main_window.check_for_update()
            update_available, latest_version = check_github_update_available(
                repo_api_url=cfg.UPDATE_CHECK_URL,
                current_version=cfg.version,
            )
            if update_available and latest_version:
                check_update_frame.descr_label.setText(f"Update available: <a href='{cfg.LATEST_RELEASE_URL}'>v{latest_version}</a>")
                check_update_frame.descr_label.setOpenExternalLinks(True)
            elif latest_version:
                check_update_frame.descr_label.setText(
                    f"""
                    <div>
                        You are using the latest version.
                        <br>
                        Last check: {time.strftime("%H:%M:%S")}
                    </div>
                    """)
            else:
                check_update_frame.descr_label.setText(
                    f"""
                    <div>
                        Failed to check for updates. Please try again later.
                        <br>
                        Or check manually <a href='{cfg.LATEST_RELEASE_URL}'>here</a>.
                    </div>
                    """)
                check_update_frame.descr_label.setOpenExternalLinks(True)

        check_update_frame = SettingButtonFrame(title=f"{cfg.app_name} v{cfg.version}",
                                                  descr="Checking for updates...",
                                                  button_text="Check for Updates",
                                                  callback=check_update)
        check_update_frame.title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        check_update()
        about_tab.layout_.addWidget(check_update_frame)


        # Add a link to the GitHub repository
        learn_more_label = QLabel(f'<a href="{cfg.LEARN_MORE_URL}" style="text-decoration: none;">Learn More</a>')
        learn_more_label.setOpenExternalLinks(True)  # Allows you to open links in the browser
        about_tab.layout_.addWidget(learn_more_label, alignment=Qt.AlignmentFlag.AlignCenter)



        # restore the selected tab
        self.tab_widget.blockSignals(False)
        self.tab_widget.setCurrentIndex(self.selected_tab)

        logger.info(f"update_tab_widget took {time.time() - start_time:.4f} seconds")













