"""
MoniTune - Modern Vertical Tabs Settings Prototype
Standalone preview focusing on the navigation layout and centered content structure.
Uses standard PySide6 widgets matching MoniTune's built-in components.
"""

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QScrollArea, QFrame, QComboBox, QCheckBox,
    QSpinBox, QProgressBar, QSlider, QStackedWidget, QListWidget,
    QListWidgetItem, QSizePolicy
)
from PySide6.QtCore import Qt, QSize


# MARK: BaseSettingFrame (Standard MoniTune Component)
class BaseSettingFrame(QFrame):
    def __init__(self, title: str, descr: str = None, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingFrame")

        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(12, 10, 12, 10)
        self.layout_.setSpacing(6)

        # Title row
        self.title_layout = QHBoxLayout()
        self.title_layout.setContentsMargins(0, 0, 0, 0)
        self.title_layout.setSpacing(10)

        # Text column (title + description)
        text_widget = QWidget()
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("SettingTitle")
        text_layout.addWidget(self.title_label)

        if descr:
            self.descr_label = QLabel(descr)
            self.descr_label.setObjectName("SettingDescr")
            self.descr_label.setWordWrap(True)
            text_layout.addWidget(self.descr_label)

        self.title_layout.addWidget(text_widget, 1)
        self.layout_.addLayout(self.title_layout)


class SettingToggleFrame(BaseSettingFrame):
    """Setting frame with a standard MoniTune Enabled/Disabled toggle button."""
    def __init__(self, title: str, descr: str = None, checked: bool = True, parent=None):
        super().__init__(title, descr, parent)
        self.toggle_btn = QPushButton("Enabled" if checked else "Disabled")
        self.toggle_btn.setObjectName("ToggleButton")
        self.toggle_btn.setCheckable(True)
        self.toggle_btn.setChecked(checked)
        self.toggle_btn.setFixedSize(78, 28)
        self.toggle_btn.toggled.connect(self._on_toggled)
        self.title_layout.addWidget(self.toggle_btn, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

    def _on_toggled(self, checked: bool):
        self.toggle_btn.setText("Enabled" if checked else "Disabled")


class SettingFrame(BaseSettingFrame):
    """Setting frame that has a title bar and a content body below a separator."""
    def __init__(self, title: str = None, descr: str = None, parent=None):
        super().__init__(title, descr, parent)

        # Subtle separator line
        sep = QFrame()
        sep.setObjectName("FrameSeparator")
        sep.setFixedHeight(1)
        self.layout_.addWidget(sep)

        # Content area
        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(0, 4, 0, 2)
        self.content_layout.setSpacing(8)
        self.layout_.addLayout(self.content_layout)


# MARK: Centered Tab Page (Exact Same Width Across All Tabs)
CONTENT_WIDTH = 700  # Exact identical width for all tabs


class ModernTab(QScrollArea):
    """
    Scrollable page wrapper that centers the content horizontally
    and strictly enforces the exact same fixed width for every tab.
    """
    def __init__(self, title: str, subtitle: str = None, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("TabScrollArea")

        # Disable horizontal scrollbar completely
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Outer viewport container
        outer_widget = QWidget()
        outer_widget.setObjectName("TabOuterWidget")
        outer_layout = QHBoxLayout(outer_widget)
        outer_layout.setContentsMargins(24, 20, 24, 24)

        # Left spacer pushes container to the center
        outer_layout.addStretch(1)

        # Main content container — fixed width guarantees identical size on all tabs
        self.container = QWidget()
        self.container.setFixedWidth(CONTENT_WIDTH)
        self.container.setObjectName("TabContainer")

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

        self.layout_.addSpacing(6)

        # Add container in the center
        outer_layout.addWidget(self.container, 0, Qt.AlignmentFlag.AlignTop)

        # Right spacer pushes container from the right to keep it centered
        outer_layout.addStretch(1)

        self.setWidget(outer_widget)

    def addWidget(self, widget: QWidget):
        self.layout_.addWidget(widget)

    def addSectionTitle(self, text: str):
        lbl = QLabel(text)
        lbl.setObjectName("SectionTitle")
        self.layout_.addSpacing(8)
        self.layout_.addWidget(lbl)


# MARK: Prototype Main Window
class SettingsWindowModern(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MoniTune Settings (Modern Vertical Layout)")
        self.resize(1020, 700)
        self.setMinimumSize(820, 500)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # -------------------------------------------------------------
        # 1. Left Sidebar Navigation
        # -------------------------------------------------------------
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 16, 10, 16)
        sidebar_layout.setSpacing(6)

        # App branding header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(6, 4, 6, 10)
        header_layout.setSpacing(8)

        logo = QLabel("☀️")
        logo.setStyleSheet("font-size: 20px;")
        title = QLabel("MoniTune")
        title.setObjectName("BrandTitle")
        badge = QLabel("v0.4.1")
        badge.setObjectName("BrandBadge")

        header_layout.addWidget(logo)
        header_layout.addWidget(title)
        header_layout.addWidget(badge)
        header_layout.addStretch()
        sidebar_layout.addWidget(header_widget)

        # Navigation List (Vertical Tabs)
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("NavList")
        self.nav_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Strictly turn off both scrollbars for the sidebar list
        self.nav_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        tabs_info = [
            ("⚙️", "General"),
            ("⚡", "Refresh Rate"),
            ("💡", "Brightness"),
            ("🔋", "Power Saving"),
            ("🎯", "Profiles"),
            ("🖥️", "DDC / CI"),
            ("ℹ️", "About"),
        ]

        item_height = 38
        for icon, name in tabs_info:
            item = QListWidgetItem(f" {icon}   {name}")
            # Height 38px, width 0 means auto-fill width without horizontal overflow
            item.setSizeHint(QSize(0, item_height))
            self.nav_list.addItem(item)

        # Set fixed height so all items fit without squishing and without vertical scrollbar
        total_list_height = len(tabs_info) * item_height + 10
        self.nav_list.setFixedHeight(total_list_height)

        sidebar_layout.addWidget(self.nav_list)
        sidebar_layout.addStretch(1)  # Absorbs empty space below tabs

        # Bottom tray indicator
        tray_hint = QLabel("Running in System Tray")
        tray_hint.setObjectName("SidebarHint")
        sidebar_layout.addWidget(tray_hint, alignment=Qt.AlignmentFlag.AlignCenter)

        root_layout.addWidget(sidebar)

        # Vertical separator line between sidebar and pages
        sep = QFrame()
        sep.setObjectName("SidebarSeparator")
        sep.setFixedWidth(1)
        root_layout.addWidget(sep)

        # -------------------------------------------------------------
        # 2. Right Content Stack
        # -------------------------------------------------------------
        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentStack")
        root_layout.addWidget(self.stack, 1)

        self._build_general_tab()
        self._build_refresh_rate_tab()
        self._build_brightness_tab()
        self._build_power_saving_tab()
        self._build_profiles_tab()
        self._build_ddcci_tab()
        self._build_about_tab()

        self.nav_list.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav_list.setCurrentRow(0)

        self._apply_styles()

    # -----------------------------------------------------------------
    # Tab 1: General
    # -----------------------------------------------------------------
    def _build_general_tab(self):
        tab = ModernTab("General", "Customize startup, theme, and break reminders.")

        tab.addSectionTitle("Startup & Behavior")
        tab.addWidget(SettingToggleFrame("Launch on startup", "Automatically start MoniTune when Windows boots.", checked=True))
        tab.addWidget(SettingToggleFrame("Rounded Corners", "Enable rounded corners for popup window.", checked=True))
        tab.addWidget(SettingToggleFrame("Show Resolutions", "Show resolution selector for each connected monitor.", checked=False))
        tab.addWidget(SettingToggleFrame("Enable Logging", "Save diagnostic logs to MoniTune.log file.", checked=False))

        tab.addSectionTitle("Appearance")
        theme_frame = BaseSettingFrame("Color Theme", "Select the interface theme.")
        theme_combo = QComboBox()
        theme_combo.addItems(["Dark (System Default)", "Light"])
        theme_combo.setFixedWidth(180)
        theme_frame.title_layout.addWidget(theme_combo, alignment=Qt.AlignmentFlag.AlignRight)
        tab.addWidget(theme_frame)

        tab.addSectionTitle("Health & Reminders")
        break_frame = SettingFrame("Break Reminder", "Notify periodically to rest your eyes.")
        toggle = QPushButton("Enabled")
        toggle.setObjectName("ToggleButton")
        toggle.setCheckable(True)
        toggle.setChecked(True)
        toggle.setFixedSize(78, 28)
        break_frame.title_layout.addWidget(toggle, alignment=Qt.AlignmentFlag.AlignRight)

        # Sub-row interval
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Reminder interval:"))
        spin = QSpinBox()
        spin.setRange(5, 120)
        spin.setValue(30)
        spin.setSuffix(" min")
        spin.setFixedWidth(100)
        r1.addStretch()
        r1.addWidget(spin)
        break_frame.content_layout.addLayout(r1)

        # Sub-row progress
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Next reminder:"))
        prog_lbl = QLabel("18 min left")
        prog_lbl.setStyleSheet("color: #0078d4; font-weight: bold;")
        r2.addStretch()
        r2.addWidget(prog_lbl)
        break_frame.content_layout.addLayout(r2)

        pbar = QProgressBar()
        pbar.setValue(40)
        pbar.setFixedHeight(5)
        pbar.setTextVisible(False)
        break_frame.content_layout.addWidget(pbar)

        tab.addWidget(break_frame)
        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Tab 2: Refresh Rate
    # -----------------------------------------------------------------
    def _build_refresh_rate_tab(self):
        tab = ModernTab("Refresh Rate", "Configure display frequency buttons and exclusions.")

        tab.addSectionTitle("Display Controls")
        tab.addWidget(SettingToggleFrame("Show Refresh Rates", "Show refresh rate buttons directly in tray popup.", checked=True))

        tab.addSectionTitle("Exclude Frequencies")
        m1_frame = SettingFrame("LG UltraGear 27GN800 (Primary)", "Select which rates to show in the menu.")
        row1 = QHBoxLayout()
        for r in ["144 Hz", "120 Hz", "60 Hz"]:
            cb = QCheckBox(r)
            cb.setChecked(True)
            row1.addWidget(cb)
        row1.addStretch()
        m1_frame.content_layout.addLayout(row1)
        tab.addWidget(m1_frame)

        m2_frame = SettingFrame("Dell P2419H (Secondary)", "Select which rates to show in the menu.")
        row2 = QHBoxLayout()
        for r in ["75 Hz", "60 Hz"]:
            cb = QCheckBox(r)
            cb.setChecked(True)
            row2.addWidget(cb)
        row2.addStretch()
        m2_frame.content_layout.addLayout(row2)
        tab.addWidget(m2_frame)

        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Tab 3: Brightness
    # -----------------------------------------------------------------
    def _build_brightness_tab(self):
        tab = ModernTab("Brightness", "Tune background brightness adjustments and popups.")

        tab.addSectionTitle("Popup Behavior")
        tab.addWidget(SettingToggleFrame("Restore Last Brightness", "Restore previous brightness level on app launch.", checked=True))
        tab.addWidget(SettingToggleFrame("Show Popup on background change", "Show flyout window when brightness changes automatically.", checked=True))
        tab.addWidget(SettingToggleFrame("Skip Popup if unchanged", "Do not show flyout if monitors already match target.", checked=True))

        pos_frame = BaseSettingFrame("Popup Corner Position", "Screen corner where popup window appears.")
        pos_combo = QComboBox()
        pos_combo.addItems(["Bottom-Right (Near Tray)", "Bottom-Left", "Top-Right", "Top-Left"])
        pos_combo.setFixedWidth(200)
        pos_frame.title_layout.addWidget(pos_combo, alignment=Qt.AlignmentFlag.AlignRight)
        tab.addWidget(pos_frame)

        tab.addSectionTitle("Time Adjustments")
        time_frame = SettingFrame("Time Adjustment", "Automatically adjust brightness depending on time of day.")
        t_btn = QPushButton("Enabled")
        t_btn.setObjectName("ToggleButton")
        t_btn.setCheckable(True)
        t_btn.setChecked(True)
        t_btn.setFixedSize(78, 28)
        time_frame.title_layout.addWidget(t_btn, alignment=Qt.AlignmentFlag.AlignRight)

        for t_label, b_val in [("08:00 (Morning)", "LG: 80% • Dell: 70%"), ("21:30 (Evening)", "LG: 30% • Dell: 25%")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(t_label))
            val_l = QLabel(b_val)
            val_l.setStyleSheet("color: #888;")
            row.addWidget(val_l)
            row.addStretch()
            e_btn = QPushButton("Edit")
            e_btn.setFixedSize(55, 24)
            row.addWidget(e_btn)
            time_frame.content_layout.addLayout(row)

        add_btn = QPushButton("+ Add a time")
        add_btn.setFixedSize(120, 28)
        time_frame.content_layout.addWidget(add_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        tab.addWidget(time_frame)
        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Tab 4: Power Saving
    # -----------------------------------------------------------------
    def _build_power_saving_tab(self):
        tab = ModernTab("Power Saving", "Limit maximum brightness to conserve power on battery.")

        tab.addSectionTitle("General Limits")
        tab.addWidget(SettingToggleFrame("Enable Power Saving Limits", "Limit maximum brightness on configured monitors.", checked=True))
        tab.addWidget(SettingToggleFrame("Follow Windows Energy Saver", "Automatically activate limits when Energy Saver turns on.", checked=True))

        tab.addSectionTitle("Monitor Limits")
        limits_frame = SettingFrame("Maximum Brightness Caps", "Set max allowed brightness per monitor in power saving mode.")

        for name, default_val in [("LG UltraGear 27GN800", 40), ("Dell P2419H", 35)]:
            hdr = QHBoxLayout()
            hdr.addWidget(QLabel(name))
            val_lbl = QLabel(f"{default_val}%")
            val_lbl.setStyleSheet("color: #0078d4; font-weight: bold;")
            hdr.addStretch()
            hdr.addWidget(val_lbl)
            limits_frame.content_layout.addLayout(hdr)

            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(10, 100)
            slider.setValue(default_val)
            slider.valueChanged.connect(lambda v, l=val_lbl: l.setText(f"{v}%"))
            limits_frame.content_layout.addWidget(slider)
            limits_frame.content_layout.addSpacing(6)

        tab.addWidget(limits_frame)
        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Tab 5: Profiles
    # -----------------------------------------------------------------
    def _build_profiles_tab(self):
        tab = ModernTab("Profiles", "Automatically adjust brightness based on the active application.")

        tab.addSectionTitle("Profile Automation")
        tab.addWidget(SettingToggleFrame("Enable Profiles", "Detect active window changes and apply monitor presets.", checked=True))

        tab.addSectionTitle("Configured Applications")
        apps_frame = SettingFrame("App List", "Custom monitor brightness levels per executable.")

        for exe, vals in [("Photoshop.exe", "90%"), ("Code.exe", "50%"), ("VLC.exe", "70%")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(exe))
            v_lbl = QLabel(f"Brightness: {vals}")
            v_lbl.setStyleSheet("color: #888;")
            row.addWidget(v_lbl)
            row.addStretch()
            del_btn = QPushButton("Delete")
            del_btn.setFixedSize(60, 24)
            row.addWidget(del_btn)
            apps_frame.content_layout.addLayout(row)

        add_p_btn = QPushButton("+ Add Profile")
        add_p_btn.setFixedSize(120, 28)
        apps_frame.content_layout.addWidget(add_p_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        tab.addWidget(apps_frame)
        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Tab 6: DDC / CI
    # -----------------------------------------------------------------
    def _build_ddcci_tab(self):
        tab = ModernTab("DDC / CI", "Hardware monitor communication and contrast adjustments.")

        tab.addSectionTitle("Hardware Controls")
        tab.addWidget(SettingToggleFrame("Show Contrast Sliders [Experimental]", "Show sliders to change hardware contrast.", checked=False))

        delay_frame = BaseSettingFrame("Hardware Delay", "Communication pause between DDC/CI commands.")
        delay_spin = QSpinBox()
        delay_spin.setRange(10, 500)
        delay_spin.setValue(50)
        delay_spin.setSuffix(" ms")
        delay_spin.setFixedWidth(100)
        delay_frame.title_layout.addWidget(delay_spin, alignment=Qt.AlignmentFlag.AlignRight)
        tab.addWidget(delay_frame)

        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Tab 7: About
    # -----------------------------------------------------------------
    def _build_about_tab(self):
        tab = ModernTab("About", "Application information, updates, and repository.")

        about_frame = SettingFrame("MoniTune v0.4.1", "Multi-monitor brightness & refresh rate manager.")
        update_btn = QPushButton("Check for Updates")
        update_btn.setFixedSize(140, 28)
        about_frame.title_layout.addWidget(update_btn, alignment=Qt.AlignmentFlag.AlignRight)

        author_row = QHBoxLayout()
        author_row.addWidget(QLabel("Author: ZDAVanO"))
        author_row.addStretch()
        author_row.addWidget(QLabel("License: MIT"))
        about_frame.content_layout.addLayout(author_row)

        tab.addWidget(about_frame)

        link_lbl = QLabel("<a href='https://github.com/ZDAVanO/MoniTune' style='color: #0078d4;'>GitHub Repository</a>")
        link_lbl.setOpenExternalLinks(True)
        tab.addWidget(link_lbl)

        self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Clean Stylesheet matching MoniTune Theme
    # -----------------------------------------------------------------
    def _apply_styles(self):
        self.setStyleSheet("""
        QMainWindow {
            background-color: #1e1e1e;
        }
        QWidget {
            font-family: 'Segoe UI', -apple-system, sans-serif;
            color: #dcdcdc;
            font-size: 13px;
        }

        /* Sidebar */
        #Sidebar {
            background-color: #181818;
        }
        #BrandTitle {
            font-size: 15px;
            font-weight: bold;
            color: #ffffff;
        }
        #BrandBadge {
            background-color: #272727;
            color: #0078d4;
            font-size: 11px;
            font-weight: 600;
            padding: 2px 6px;
            border-radius: 4px;
        }
        #SidebarHint {
            color: #666666;
            font-size: 11px;
        }
        #SidebarSeparator {
            background-color: #2b2b2b;
            border: none;
        }

        /* Navigation List */
        #NavList {
            background-color: transparent;
            border: none;
            outline: none;
        }
        #NavList::item {
            color: #b5b5b5;
            border-radius: 6px;
            padding-left: 6px;
        }
        #NavList::item:hover {
            background-color: #262626;
            color: #ffffff;
        }
        #NavList::item:selected {
            background-color: #2a2a2a;
            color: #0078d4;
            font-weight: 600;
            border-left: 3px solid #0078d4;
        }

        /* Content Area */
        #TabScrollArea, #TabOuterWidget {
            background-color: #1e1e1e;
            border: none;
        }

        /* Page Titles */
        #PageTitle {
            font-size: 22px;
            font-weight: bold;
            color: #ffffff;
        }
        #PageSubtitle {
            font-size: 13px;
            color: #888888;
        }
        #SectionTitle {
            font-size: 13px;
            font-weight: bold;
            color: #ffffff;
        }

        /* Setting Frames (Standard MoniTune Cards) */
        QFrame#SettingFrame {
            background-color: #262626;
            border: 1px solid #333333;
            border-radius: 6px;
        }
        #FrameSeparator {
            background-color: #333333;
            border: none;
        }

        #SettingTitle {
            font-weight: 600;
            color: #ffffff;
            font-size: 13px;
        }
        #SettingDescr {
            color: #8c8c8c;
            font-size: 12px;
        }

        /* Standard Controls */
        QPushButton {
            background-color: #323232;
            border: 1px solid #444444;
            border-radius: 4px;
            color: #ffffff;
            padding: 4px 10px;
        }
        QPushButton:hover {
            background-color: #3d3d3d;
            border-color: #555555;
        }
        QPushButton:pressed {
            background-color: #282828;
        }

        QPushButton#ToggleButton:checked {
            background-color: #0078d4;
            border-color: #0078d4;
            color: #ffffff;
            font-weight: 600;
        }

        QComboBox, QSpinBox {
            background-color: #2d2d2d;
            border: 1px solid #444444;
            border-radius: 4px;
            padding: 4px 8px;
            color: #ffffff;
        }
        QComboBox::drop-down {
            border: none;
        }
        QComboBox QAbstractItemView {
            background-color: #252525;
            border: 1px solid #3c3c3c;
            selection-background-color: #0078d4;
            color: #ffffff;
        }

        QCheckBox {
            color: #cccccc;
            spacing: 6px;
        }

        QSlider::groove:horizontal {
            height: 4px;
            background: #383838;
            border-radius: 2px;
        }
        QSlider::sub-page:horizontal {
            background: #0078d4;
            border-radius: 2px;
        }
        QSlider::handle:horizontal {
            background: #ffffff;
            width: 14px;
            margin-top: -5px;
            margin-bottom: -5px;
            border-radius: 7px;
        }

        QProgressBar {
            background-color: #333333;
            border: none;
            border-radius: 2px;
        }
        QProgressBar::chunk {
            background-color: #0078d4;
            border-radius: 2px;
        }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SettingsWindowModern()
    window.show()
    sys.exit(app.exec())
