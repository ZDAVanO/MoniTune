"""
MoniTune - Modern Settings Window Skeleton (Windows 11 Unified Canvas)
======================================================================

Key design properties:
1. Centered Content on Wide Windows:
   - Content container is strictly centered with equal stretch margins on both sides.
   - Max-width capped at 680px so it never over-stretches.

2. Smooth Shrinking on Small Windows (No Clipping):
   - When resized down to minimum size, container shrinks smoothly with the window.
   - No clipping on the right edge (word-wrap enabled).
   - Sidebar width is compact (165px), keeping tabs and content well-balanced.

3. Unified Canvas (like native Windows 11 Settings):
   - Sidebar has NO distinct background color and NO separator line.
   - The entire window shares the exact same continuous Mica surface.
   - Neutral styling for both Dark & Light themes.
"""

import sys
import ctypes
from ctypes import c_int, byref, Structure
from services.settings_manager import get_settings
from settings_window import (
    SettingToggleFrame, 
    BreakReminderSettingFrame, 
    TrayIconSelector,
    SettingFrame,
    SettingButtonFrame
)
from utils.monitor_utils import get_monitors
import config as cfg

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QScrollArea, QFrame, QStackedWidget, QListWidget,
    QListWidgetItem, QSizePolicy, QCheckBox, QLineEdit, QMessageBox
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, QSize


# MARK: Windows 11 DWM Mica Helper
class MARGINS(Structure):
    _fields_ = [
        ('cxLeftWidth', c_int),
        ('cxRightWidth', c_int),
        ('cyTopHeight', c_int),
        ('cyBottomHeight', c_int),
    ]


def apply_windows_mica(window: QMainWindow, is_dark: bool) -> bool:
    """
    Applies native Windows 11 Mica backdrop and dark/light titlebar via dwmapi.dll.
    Returns True on success, False if unsupported.
    """
    try:
        hwnd = int(window.winId())
        dwmapi = ctypes.windll.dwmapi

        # 1. Extend DWM frame into client area
        margins = MARGINS(-1, -1, -1, -1)
        dwmapi.DwmExtendFrameIntoClientArea(hwnd, byref(margins))

        # 2. Set System Backdrop Type: 2 = Mica
        DWMWA_SYSTEMBACKDROP_TYPE = 38
        backdrop = c_int(2)
        dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_SYSTEMBACKDROP_TYPE, byref(backdrop), ctypes.sizeof(backdrop)
        )

        # 3. Synchronize native Titlebar & Backdrop tone (Dark vs Light)
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        dark_flag = c_int(1 if is_dark else 0)
        dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, byref(dark_flag), ctypes.sizeof(dark_flag)
        )
        return True
    except Exception:
        return False


# MARK: ModernTab (Reusable Responsive Page Container)
class ModernTab(QScrollArea):
    """
    Drop-in replacement for MoniTune's legacy ScrollableTab.

    Usage:
        tab = ModernTab("Brightness", "Tune display brightness levels.")
        tab.layout_.addWidget(SettingFrame(...))
    """
    def __init__(self, title: str, subtitle: str = None, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("TabScrollArea")

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        outer_widget = QWidget()
        outer_widget.setObjectName("TabOuterWidget")
        outer_layout = QHBoxLayout(outer_widget)
        outer_layout.setContentsMargins(8, 14, 8, 20)

        # 1. Left stretch space to center container on wide windows
        outer_layout.addStretch(1)

        # 2. Main content container:
        #    - maximumWidth(680) keeps it centered and readable on wide windows
        #    - Expanding size policy allows it to shrink smoothly on small windows
        self.container = QWidget()
        self.container.setMaximumWidth(680)
        self.container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.container.setObjectName("TabContainer")

        # Public layout compatible with legacy ScrollableTab.layout_
        self.layout_ = QVBoxLayout(self.container)
        self.layout_.setContentsMargins(0, 0, 0, 0)
        self.layout_.setSpacing(10)
        self.layout_.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Header Title
        title_label = QLabel(title)
        title_label.setObjectName("PageTitle")
        self.layout_.addWidget(title_label)

        if subtitle:
            sub_label = QLabel(subtitle)
            sub_label.setObjectName("PageSubtitle")
            sub_label.setWordWrap(True)
            self.layout_.addWidget(sub_label)

        self.layout_.addSpacing(4)

        # High stretch factor (100) ensures container takes full width up to 680px,
        # then side stretches take over equally to keep it strictly centered
        outer_layout.addWidget(self.container, 100, Qt.AlignmentFlag.AlignTop)

        # 3. Right stretch space to center container on wide windows
        outer_layout.addStretch(1)

        self.setWidget(outer_widget)
        self.viewport().setAutoFillBackground(False)
        outer_widget.setAutoFillBackground(False)

    def add_widget(self, widget: QWidget):
        self.layout_.addWidget(widget)

    def add_section_title(self, text: str):
        lbl = QLabel(text)
        lbl.setObjectName("SectionTitle")
        self.layout_.addSpacing(8)
        self.layout_.addWidget(lbl)


# MARK: Main Settings Window Skeleton
class SettingsWindowModern(QMainWindow):
    """
    Modern Settings Window with unified Windows 11 background:
    - Sidebar and content share the exact same continuous canvas.
    - Centered content on wide windows.
    - Responsive width: shrinks smoothly without clipping.
    """

    TABS = [
        ("General", "Customize application startup, themes, and break reminders."),
        ("Refresh Rate", "Configure display frequency toggles and exclusions."),
        ("Brightness", "Background transitions, popups, and scheduled times."),
        ("Power Saving", "Limit maximum display brightness to conserve energy."),
        ("Profiles", "Application-specific brightness presets."),
        ("DDC / CI", "Hardware monitor communication protocols and delays."),
        ("About", "Application information, updates, and repository."),
    ]

    def __init__(self, main_window=None, initial_theme: str = "Dark"):
        super().__init__()
        self.main_window = main_window
        self.theme = getattr(main_window, "theme", initial_theme) if main_window else initial_theme
        self.color_theme = getattr(main_window, "color_theme", self.theme) if main_window else self.theme
        self.settings = getattr(main_window, "settings", None) or get_settings()

        self.setWindowTitle("Settings")
        self.resize(900, 620)
        self.setMinimumSize(640, 400)

        # Enable translucency so Windows 11 Mica backdrop is continuous across the window
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        central_widget = QWidget()
        central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(6)

        # -------------------------------------------------------------
        # 1. Left Sidebar (Compact 165px, Unified Canvas)
        # -------------------------------------------------------------
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(165)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(4, 6, 4, 6)
        sidebar_layout.setSpacing(4)

        # Header Title
        header_title = QLabel("MoniTune")
        header_title.setObjectName("BrandTitle")
        sidebar_layout.addWidget(header_title)
        sidebar_layout.addSpacing(6)

        # Navigation List (Vertical Tabs)
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("NavList")
        self.nav_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.nav_list.setFrameShape(QFrame.Shape.NoFrame)
        self.nav_list.viewport().setAutoFillBackground(False)
        self.nav_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        item_height = 36
        for name, _ in self.TABS:
            item = QListWidgetItem(name)
            item.setSizeHint(QSize(0, item_height))
            self.nav_list.addItem(item)

        total_list_height = len(self.TABS) * item_height + 6
        self.nav_list.setFixedHeight(total_list_height)

        sidebar_layout.addWidget(self.nav_list)
        sidebar_layout.addStretch(1)

        # Theme toggle button for previewing
        self.theme_toggle_btn = QPushButton("Toggle Light / Dark")
        self.theme_toggle_btn.setObjectName("ThemeToggleButton")
        self.theme_toggle_btn.clicked.connect(self._toggle_theme)
        sidebar_layout.addWidget(self.theme_toggle_btn)

        root_layout.addWidget(sidebar)

        # -------------------------------------------------------------
        # 2. Right Content Stack (QStackedWidget)
        # -------------------------------------------------------------
        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentStack")
        root_layout.addWidget(self.stack, 1)

        self._build_tabs()

        self.nav_list.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav_list.setCurrentRow(0)

        # Apply initial theme
        self.set_theme(self.theme)

        # Fluent Mica Card styling: translucent background allows Mica to shine through
        is_dark = (self.theme == "Dark")
        card_bg = "rgba(255, 255, 255, 0.05)" if is_dark else "rgba(255, 255, 255, 0.65)"
        card_border = "rgba(255, 255, 255, 0.08)" if is_dark else "rgba(0, 0, 0, 0.08)"

        self.setStyleSheet(f"""
        QFrame#SettingFrame {{
            background-color: {card_bg};
            border: 1px solid {card_border};
            border-radius: 8px;
        }}
        """)

    def __getattr__(self, name: str):
        if hasattr(self, "settings") and hasattr(self.settings, name):
            return getattr(self.settings, name)
        raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")

    def update_autostart(self, checked=None): pass
    def update_central_widget(self, checked=None): pass
    def update_logging(self, checked=None): pass
    def update_tab_widget(self, force=False): pass

    def closeEvent(self, event):
        if self.main_window:
            self.main_window.settings_window = None
        super().closeEvent(event)

    def showEvent(self, event):
        super().showEvent(event)
        apply_windows_mica(self, is_dark=(self.theme == "Dark"))

    def _build_tabs(self):
        """Instantiate ModernTab pages."""
        for name, subtitle in self.TABS:
            tab = ModernTab(title=name, subtitle=subtitle)
            if name == "General":
                self._build_general_tab(tab)
            else:
                placeholder_card = QFrame()
                placeholder_card.setObjectName("SettingCardPlaceholder")
                card_layout = QVBoxLayout(placeholder_card)
                card_layout.setContentsMargins(14, 14, 14, 14)

                label = QLabel(
                    f"Content for '{name}' tab.\n"
                    f"Plug existing MoniTune SettingFrames here via tab.layout_.addWidget(...)"
                )
                label.setObjectName("PlaceholderLabel")
                label.setWordWrap(True)  # Essential: allows card to shrink smoothly on narrow windows
                card_layout.addWidget(label)

                tab.layout_.addWidget(placeholder_card)
            self.stack.addWidget(tab)

    def _build_general_tab(self, tab: ModernTab):
        target = self.main_window or self

        # 1. Startup & Window Behavior toggles
        tab.layout_.addWidget(SettingToggleFrame(
            main_window=target,
            title="Launch on startup",
            descr=None,
            setting_name="launch_on_startup",
            reg_setting_name="LaunchOnStartup",
            callback=getattr(target, "update_autostart", None)
        ))

        tab.layout_.addWidget(SettingToggleFrame(
            main_window=target,
            title="Rounded Corners",
            descr="Enable rounded corners for the main window.",
            setting_name="enable_rounded_corners",
            reg_setting_name="EnableRoundedCorners",
            callback=getattr(target, "update_central_widget", None)
        ))

        tab.layout_.addWidget(SettingToggleFrame(
            main_window=target,
            title="Show Resolutions",
            descr="Show resolution selector for each monitor.",
            setting_name="show_resolution",
            reg_setting_name="ShowResolution"
        ))

        tab.layout_.addWidget(SettingToggleFrame(
            main_window=target,
            title="Fusion Theme [Experimental]",
            descr="Enable Fusion theme. Requires app restart.",
            setting_name="enable_fusion_theme",
            reg_setting_name="EnableFusionTheme",
            after_restart=True
        ))

        tab.layout_.addWidget(SettingToggleFrame(
            main_window=target,
            title="Enable Logging",
            descr="Save application logs to MoniTune.log file.",
            setting_name="enable_logging",
            reg_setting_name="EnableLogging",
            callback=getattr(target, "update_logging", None)
        ))

        # 2. Eye Break Reminder
        tab.layout_.addWidget(BreakReminderSettingFrame(target))

        # 3. Tray Icon Selector
        tray_selector = TrayIconSelector(target)
        tray_icon = getattr(self.settings, "tray_icon", "monitune")
        tray_selector.select_icon(tray_icon)
        tab.layout_.addWidget(tray_selector)

        # 4. Monitor Management (Hide Displays, Rename, Reorder)
        monitors_info = get_monitors()
        if monitors_info:
            monitors_dict = {m.serial: m for m in monitors_info}
            reg_order = getattr(self.settings, "monitors_order", [])
            monitors_order = [s for s in reg_order if s in monitors_dict]
            monitors_order += [m.serial for m in monitors_info if m.serial not in monitors_order]
            custom_names = getattr(self.settings, "custom_monitor_names", {})

            display_names = {}
            for m in monitors_info:
                s = m.serial
                if s in custom_names:
                    display_names[s] = f"{custom_names[s]} ({m.display_name})"
                else:
                    display_names[s] = m.display_name

            # MARK: Hide Displays
            hidden_displays = list(getattr(self.settings, "hidden_displays", []))

            def update_hidden(monitor_id, state):
                current = list(getattr(self.settings, "hidden_displays", []))
                if state == 2:  # checked -> visible
                    if monitor_id in current:
                        current.remove(monitor_id)
                else:  # unchecked -> hidden
                    if monitor_id not in current:
                        current.append(monitor_id)
                self.settings.hidden_displays = current

            hide_displays_frame = SettingFrame(self, "Hide Displays")
            for serial in monitors_order:
                cb = QCheckBox(display_names[serial])
                cb.setChecked(serial not in hidden_displays)
                cb.stateChanged.connect(lambda state, s=serial: update_hidden(s, state))
                hide_displays_frame.content_layout.addWidget(cb)
            tab.layout_.addWidget(hide_displays_frame)

            # MARK: Rename Monitors
            def save_monitor_name(monitor_id, new_name):
                c_names = dict(getattr(self.settings, "custom_monitor_names", {}))
                if 0 < len(new_name) <= 50:
                    c_names[monitor_id] = new_name
                elif len(new_name) == 0:
                    c_names.pop(monitor_id, None)
                self.settings.custom_monitor_names = c_names

            rename_monitors_frame = SettingFrame(self, "Rename Monitors")
            for serial in monitors_order:
                row_frame = QWidget()
                row_layout = QHBoxLayout(row_frame)
                row_layout.setContentsMargins(0, 0, 0, 0)

                icon = QLabel()
                icon.setPixmap(QIcon(cfg.icons["monitor"][self.theme]).pixmap(22, 22))
                row_layout.addWidget(icon)

                label = QLabel(monitors_dict[serial].display_name)
                label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                row_layout.addWidget(label)

                entry = QLineEdit()
                entry.setStyleSheet("padding: 4px 4px;")
                entry.setPlaceholderText("Enter new name")
                entry.setMaxLength(25)
                entry.setText(custom_names.get(serial, ""))
                entry.textChanged.connect(lambda text, s=serial: save_monitor_name(s, text))
                row_layout.addWidget(entry)

                row_layout.setStretch(0, 0)
                row_layout.setStretch(1, 1)
                row_layout.setStretch(2, 1)
                rename_monitors_frame.content_layout.addWidget(row_frame)
            tab.layout_.addWidget(rename_monitors_frame)

            # MARK: Reorder Monitors
            reorder_frame = SettingFrame(self, "Reorder Monitors")
            reorder_frame.content_layout.setContentsMargins(1, 0, 1, 3)
            reorder_frame.content_layout.setSpacing(0)

            list_widget = QListWidget()
            list_widget.setFrameShape(QFrame.Shape.NoFrame)
            list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            item_h = 36
            list_widget.setFixedHeight(len(monitors_order) * item_h)
            list_widget.setStyleSheet("""
                QListWidget { background: transparent; }
                QListWidget::item { padding: 0px; border: none; }
            """)
            list_widget.setDragDropMode(QListWidget.DragDropMode.InternalMove)

            def save_order():
                new_order = [list_widget.item(i).data(Qt.ItemDataRole.UserRole) for i in range(list_widget.count())]
                self.settings.monitors_order = new_order

            list_widget.model().rowsMoved.connect(save_order)

            for serial in monitors_order:
                item = QListWidgetItem()
                item.setData(Qt.ItemDataRole.UserRole, serial)
                item.setSizeHint(QSize(0, item_h))

                row_w = QWidget()
                row_w.setFixedHeight(item_h)
                r_layout = QHBoxLayout(row_w)
                r_layout.setContentsMargins(8, 0, 8, 0)

                icon = QLabel()
                icon.setPixmap(QIcon(cfg.icons["monitor"][self.theme]).pixmap(22, 22))
                icon.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                r_layout.addWidget(icon)

                lbl = QLabel(display_names[serial])
                r_layout.addWidget(lbl)

                list_widget.addItem(item)
                list_widget.setItemWidget(item, row_w)

            reorder_frame.content_layout.addWidget(list_widget)
            tab.layout_.addWidget(reorder_frame)

        # 5. Reset Settings Frame
        def confirm_and_delete():
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.NoIcon)
            msg_box.setWindowTitle("Confirm Reset")
            msg_box.setText("Are you sure you want to reset settings?\n"
                            "This action cannot be undone.\n\n"
                            "Changes will take effect after restarting the application.")
            msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)
            if msg_box.exec() == QMessageBox.StandardButton.Yes:
                self.settings.reset_to_defaults()

        reset_frame = SettingButtonFrame(
            title="Reset settings",
            descr="Hit this button to clear config.",
            button_text="Reset Settings",
            callback=confirm_and_delete
        )
        tab.layout_.addWidget(reset_frame)

    # -----------------------------------------------------------------
    # Unified Theme Management (Minimal CSS, No Hardcoded Boilerplate)
    # -----------------------------------------------------------------
    def _toggle_theme(self):
        new_theme = "Light" if self.theme == "Dark" else "Dark"
        self.set_theme(new_theme)

    def set_theme(self, theme_name: str):
        return
        """
        Switches between Dark and Light mode.
        All colors derive from simple base tokens; no per-element micro-styling.
        """
        self.theme = theme_name
        is_dark = (self.theme == "Dark")

        # Update Windows 11 DWM Mica & Titlebar mode
        apply_windows_mica(self, is_dark=is_dark)

        # Base contrast tokens (Dark vs Light)
        text_color = "#ffffff" if is_dark else "#1a1a1a"
        sub_color = "#999999" if is_dark else "#666666"
        card_bg = "rgba(255, 255, 255, 0.05)" if is_dark else "rgba(255, 255, 255, 0.65)"
        card_border = "rgba(255, 255, 255, 0.10)" if is_dark else "rgba(0, 0, 0, 0.10)"

        self.setStyleSheet(f"""
        /* 1. Continuous Unified Canvas across the entire window */
        QMainWindow, #CentralWidget, #Sidebar, #TabScrollArea, #TabOuterWidget, #ContentStack {{
            background-color: transparent;
        }}
        QWidget {{
            font-family: 'Segoe UI', -apple-system, sans-serif;
            color: {text_color};
            font-size: 13px;
        }}

        /* 2. Navigation Items sit directly on the continuous canvas */
        #NavList {{
            background-color: transparent;
            border: none;
            outline: none;
        }}
        #NavList::item {{
            color: {text_color};
            border-radius: 6px;
            padding-left: 10px;
        }}
        #NavList::item:hover {{
            background-color: rgba(128, 128, 128, 0.08);
        }}
        #NavList::item:selected {{
            background-color: rgba(128, 128, 128, 0.16);
            font-weight: 600;
        }}

        /* 3. Typography */
        #BrandTitle {{
            font-size: 15px;
            font-weight: bold;
            color: {text_color};
            padding-left: 8px;
        }}
        #PageTitle {{
            font-size: 20px;
            font-weight: bold;
            color: {text_color};
        }}
        #PageSubtitle, #SectionTitle {{
            font-size: 12px;
            color: {sub_color};
        }}

        /* 4. Cards / Setting Frames */
        #SettingCardPlaceholder {{
            background-color: {card_bg};
            border: 1px dashed {card_border};
            border-radius: 6px;
        }}
        #PlaceholderLabel {{
            color: {sub_color};
            font-size: 13px;
        }}

        /* 5. Theme Toggle Button */
        #ThemeToggleButton {{
            background-color: rgba(128, 128, 128, 0.1);
            border: 1px solid rgba(128, 128, 128, 0.2);
            border-radius: 4px;
            color: {text_color};
            padding: 5px;
            font-size: 12px;
        }}
        #ThemeToggleButton:hover {{
            background-color: rgba(128, 128, 128, 0.18);
        }}
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    # window = SettingsWindowModern(initial_theme="Dark")
    window = SettingsWindowModern()
    window.show()
    sys.exit(app.exec())
