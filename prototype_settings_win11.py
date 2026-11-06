"""
MoniTune - Modern Windows 11 Settings Prototype
Standalone UI preview built purely with PySide6 & QSS.
Independent from the main application state and registry.
"""

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QScrollArea, QFrame, QComboBox, QCheckBox,
    QSpinBox, QProgressBar, QSlider, QStackedWidget, QListWidget,
    QListWidgetItem, QSizePolicy, QSpacerItem, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, Property, QEasingCurve, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QBrush


# MARK: Modern Windows 11 Switch Widget
class ModernSwitch(QWidget):
    """Smooth animated Windows 11 style toggle switch."""
    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self.setFixedSize(44, 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._checked = checked
        self._thumb_position = 22 if checked else 2

        self.anim = QPropertyAnimation(self, b"thumb_position", self)
        self.anim.setDuration(160)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutQuad)

    def get_thumb_position(self):
        return self._thumb_position

    def set_thumb_position(self, pos):
        self._thumb_position = pos
        self.update()

    thumb_position = Property(float, get_thumb_position, set_thumb_position)

    def isChecked(self):
        return self._checked

    def setChecked(self, checked):
        if self._checked != checked:
            self._checked = checked
            self.anim.stop()
            self.anim.setStartValue(self._thumb_position)
            self.anim.setEndValue(24 if checked else 3)
            self.anim.start()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self._checked)
            super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Track colors
        if self._checked:
            track_brush = QBrush(QColor("#0078d4"))  # Windows 11 Accent Blue
            border_pen = QPen(QColor("#0078d4"))
            thumb_color = QColor("#ffffff")
        else:
            track_brush = QBrush(QColor("#2d2d2d"))
            border_pen = QPen(QColor("#4f4f4f"), 1)
            thumb_color = QColor("#cecece")

        # Draw pill track
        painter.setBrush(track_brush)
        painter.setPen(border_pen)
        painter.drawRoundedRect(1, 1, self.width() - 2, self.height() - 2, 10, 10)

        # Draw circle thumb
        painter.setBrush(QBrush(thumb_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(self._thumb_position), 3, 16, 16)


# MARK: Card Layout Containers
class SettingCard(QFrame):
    """Single standalone setting card or container."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingCard")
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(16, 12, 16, 12)
        self.layout().setSpacing(10)


class SettingRow(QWidget):
    """A single row with title + description on the left, and control widget on the right."""
    def __init__(self, title: str, descr: str = None, control: QWidget = None, parent=None):
        super().__init__(parent)
        h_layout = QHBoxLayout(self)
        h_layout.setContentsMargins(0, 4, 0, 4)
        h_layout.setSpacing(16)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setObjectName("SettingRowTitle")
        text_layout.addWidget(title_label)

        if descr:
            descr_label = QLabel(descr)
            descr_label.setObjectName("SettingRowDescr")
            descr_label.setWordWrap(True)
            text_layout.addWidget(descr_label)

        h_layout.addLayout(text_layout, 1)

        if control:
            h_layout.addWidget(control, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)


class CardGroup(QFrame):
    """Card grouping multiple SettingRows with separator lines."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CardGroup")
        self.box_layout = QVBoxLayout(self)
        self.box_layout.setContentsMargins(16, 8, 16, 8)
        self.box_layout.setSpacing(0)

    def add_row(self, title: str, descr: str = None, control: QWidget = None):
        if self.box_layout.count() > 0:
            sep = QFrame()
            sep.setObjectName("CardSeparator")
            sep.setFixedHeight(1)
            self.box_layout.addWidget(sep)

        row = SettingRow(title, descr, control)
        self.box_layout.addWidget(row)
        return row


# MARK: Page Template (Max-Width Constrained)
class ModernPage(QScrollArea):
    """Scrollable page whose content is capped at a max-width (e.g. 740px)."""
    def __init__(self, title: str, subtitle: str = None, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("ModernPageScroll")

        outer_widget = QWidget()
        outer_widget.setObjectName("ModernPageOuter")
        outer_layout = QHBoxLayout(outer_widget)
        outer_layout.setContentsMargins(28, 24, 28, 30)

        # Container capped at 740px to prevent awkward stretching on wide windows
        self.container = QWidget()
        self.container.setMaximumWidth(740)
        self.container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        self.content_layout = QVBoxLayout(self.container)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(14)

        # Header Title
        title_label = QLabel(title)
        title_label.setObjectName("PageTitle")
        self.content_layout.addWidget(title_label)

        if subtitle:
            sub_label = QLabel(subtitle)
            sub_label.setObjectName("PageSubtitle")
            sub_label.setWordWrap(True)
            self.content_layout.addWidget(sub_label)

        self.content_layout.addSpacing(6)

        # Add container aligned to the left, with an expanding spacer to absorb extra window width
        outer_layout.addWidget(self.container, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        outer_layout.addStretch(1)

        self.setWidget(outer_widget)

    def add_widget(self, widget: QWidget):
        self.content_layout.addWidget(widget)

    def add_section_header(self, text: str):
        lbl = QLabel(text)
        lbl.setObjectName("SectionHeader")
        self.content_layout.addSpacing(6)
        self.content_layout.addWidget(lbl)


# MARK: Modern Settings Window Prototype
class ModernSettingsPrototype(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MoniTune Settings — Modern UI Preview")
        self.resize(980, 680)
        self.setMinimumSize(780, 520)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # -------------------------------------------------------------
        # 1. Left Sidebar Navigation
        # -------------------------------------------------------------
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 18, 12, 16)
        sidebar_layout.setSpacing(8)

        # App brand header
        brand_layout = QHBoxLayout()
        brand_layout.setContentsMargins(8, 4, 8, 12)
        brand_icon = QLabel("☀️")
        brand_icon.setStyleSheet("font-size: 22px;")
        brand_title = QLabel("MoniTune")
        brand_title.setObjectName("BrandTitle")
        brand_badge = QLabel("v0.4.1")
        brand_badge.setObjectName("BrandBadge")

        brand_layout.addWidget(brand_icon)
        brand_layout.addWidget(brand_title)
        brand_layout.addWidget(brand_badge)
        brand_layout.addStretch()
        sidebar_layout.addLayout(brand_layout)

        # Navigation List
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("NavList")
        self.nav_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        nav_items = [
            ("⚙️", "General"),
            ("⚡", "Refresh Rate"),
            ("💡", "Brightness"),
            ("🔋", "Power Saving"),
            ("🎯", "Profiles"),
            ("🖥️", "DDC / CI"),
            ("ℹ️", "About"),
        ]

        for icon, title in nav_items:
            item = QListWidgetItem(f"  {icon}   {title}")
            item.setSizeHint(QSize(200, 38))
            self.nav_list.addItem(item)

        sidebar_layout.addWidget(self.nav_list)
        sidebar_layout.addStretch(1)

        # Sidebar footer button
        tray_hint = QLabel("Running in System Tray")
        tray_hint.setObjectName("SidebarFooterHint")
        sidebar_layout.addWidget(tray_hint, alignment=Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(sidebar)

        # Vertical separator line
        v_sep = QFrame()
        v_sep.setObjectName("VerticalSeparator")
        v_sep.setFixedWidth(1)
        main_layout.addWidget(v_sep)

        # -------------------------------------------------------------
        # 2. Right Content Pages Stack
        # -------------------------------------------------------------
        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentStack")
        main_layout.addWidget(self.stack, 1)

        # Populate all pages
        self._build_general_page()
        self._build_refresh_rate_page()
        self._build_brightness_page()
        self._build_power_saving_page()
        self._build_profiles_page()
        self._build_ddcci_page()
        self._build_about_page()

        # Connect navigation
        self.nav_list.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav_list.setCurrentRow(0)

        # Apply Global Modern Dark Stylesheet
        self._apply_styles()

    # -----------------------------------------------------------------
    # PAGE 1: General
    # -----------------------------------------------------------------
    def _build_general_page(self):
        page = ModernPage("General", "Customize application startup, interface behavior, and health reminders.")

        # System Integration Group
        page.add_section_header("Startup & Behavior")
        startup_group = CardGroup()
        startup_group.add_row(
            "Launch on startup",
            "Automatically start MoniTune when Windows boots.",
            ModernSwitch(checked=True)
        )
        startup_group.add_row(
            "Rounded Corners",
            "Use Windows 11 style rounded corners for popup window.",
            ModernSwitch(checked=True)
        )
        startup_group.add_row(
            "Show Resolutions",
            "Display resolution selector for each connected monitor.",
            ModernSwitch(checked=False)
        )
        startup_group.add_row(
            "Enable Logging",
            "Save diagnostic output to MoniTune.log file.",
            ModernSwitch(checked=False)
        )
        page.add_widget(startup_group)

        # Appearance Group
        page.add_section_header("Appearance")
        app_group = CardGroup()

        theme_combo = QComboBox()
        theme_combo.addItems(["Dark (Recommended)", "Light", "System Default"])
        app_group.add_row(
            "Color Theme",
            "Choose the color appearance of MoniTune interface.",
            theme_combo
        )

        tray_combo = QComboBox()
        tray_combo.addItems(["Light Sun Icon", "Dark Minimal", "Accent Color"])
        app_group.add_row(
            "Tray Icon Style",
            "Select the icon shown in the Windows notification area.",
            tray_combo
        )
        page.add_widget(app_group)

        # Break Reminder Group
        page.add_section_header("Health & Breaks")
        break_card = SettingCard()

        top_row = SettingRow(
            "Break Reminders",
            "Notify you periodically to take a rest and look away from screens.",
            ModernSwitch(checked=True)
        )
        break_card.layout().addWidget(top_row)

        # Sub-options inside card
        sub_layout = QVBoxLayout()
        sub_layout.setContentsMargins(12, 6, 12, 6)
        sub_layout.setSpacing(10)

        # Interval row
        interval_row = QHBoxLayout()
        interval_lbl = QLabel("Reminder interval:")
        interval_lbl.setStyleSheet("color: #ccc; font-size: 13px;")
        interval_spin = QSpinBox()
        interval_spin.setRange(5, 120)
        interval_spin.setValue(30)
        interval_spin.setSuffix(" min")
        interval_spin.setFixedWidth(110)
        interval_row.addWidget(interval_lbl)
        interval_row.addStretch()
        interval_row.addWidget(interval_spin)
        sub_layout.addLayout(interval_row)

        # Progress bar
        prog_header = QHBoxLayout()
        prog_title = QLabel("Next reminder in:")
        prog_title.setStyleSheet("color: #888; font-size: 12px;")
        prog_time = QLabel("18 min left")
        prog_time.setStyleSheet("color: #0078d4; font-weight: bold; font-size: 12px;")
        prog_header.addWidget(prog_title)
        prog_header.addStretch()
        prog_header.addWidget(prog_time)
        sub_layout.addLayout(prog_header)

        pbar = QProgressBar()
        pbar.setValue(40)
        pbar.setFixedHeight(5)
        pbar.setTextVisible(False)
        sub_layout.addWidget(pbar)

        break_card.layout().addLayout(sub_layout)
        page.add_widget(break_card)

        # Manage Displays Group
        page.add_section_header("Manage Monitors")
        disp_group = CardGroup()
        disp_group.add_row("Display 1 (LG UltraGear 27GN800)", "Show in popup menu", QCheckBox("Visible"))
        disp_group.add_row("Display 2 (Dell P2419H)", "Show in popup menu", QCheckBox("Visible"))
        page.add_widget(disp_group)

        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # PAGE 2: Refresh Rate
    # -----------------------------------------------------------------
    def _build_refresh_rate_page(self):
        page = ModernPage("Refresh Rate", "Configure display frequency toggles and exclude unused refresh modes.")

        page.add_section_header("Display Modes")
        rr_group = CardGroup()
        rr_group.add_row(
            "Show Refresh Rates",
            "Display refresh rate switcher buttons directly in the tray popup.",
            ModernSwitch(checked=True)
        )
        page.add_widget(rr_group)

        page.add_section_header("Available Rates per Monitor")

        # Monitor 1 Card
        m1_card = SettingCard()
        m1_row = SettingRow("LG 27GN800 (Primary)", "Select which frequencies to display in the menu")
        m1_card.layout().addWidget(m1_row)

        m1_rates_layout = QHBoxLayout()
        for rate in ["144 Hz", "120 Hz", "60 Hz"]:
            cb = QCheckBox(rate)
            cb.setChecked(True)
            m1_rates_layout.addWidget(cb)
        m1_rates_layout.addStretch()
        m1_card.layout().addLayout(m1_rates_layout)
        page.add_widget(m1_card)

        # Monitor 2 Card
        m2_card = SettingCard()
        m2_row = SettingRow("Dell P2419H (Secondary)", "Select which frequencies to display in the menu")
        m2_card.layout().addWidget(m2_row)

        m2_rates_layout = QHBoxLayout()
        for rate in ["75 Hz", "60 Hz"]:
            cb = QCheckBox(rate)
            cb.setChecked(True)
            m2_rates_layout.addWidget(cb)
        m2_rates_layout.addStretch()
        m2_card.layout().addLayout(m2_rates_layout)
        page.add_widget(m2_card)

        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # PAGE 3: Brightness
    # -----------------------------------------------------------------
    def _build_brightness_page(self):
        page = ModernPage("Brightness", "Tune automatic transitions, popup behaviors, and scheduled day/night levels.")

        page.add_section_header("General Behavior")
        b_group = CardGroup()
        b_group.add_row(
            "Restore Last Brightness",
            "Restore previous monitor brightness levels when application restarts.",
            ModernSwitch(checked=True)
        )
        b_group.add_row(
            "Show Popup on Background Change",
            "Briefly flash the tray flyout when brightness changes automatically.",
            ModernSwitch(checked=True)
        )
        b_group.add_row(
            "Skip Popup if Unchanged",
            "Suppress flyout notification if target brightness already matches.",
            ModernSwitch(checked=True)
        )

        pos_combo = QComboBox()
        pos_combo.addItems(["Bottom-Right (Near Tray)", "Bottom-Left", "Top-Right", "Top-Left"])
        b_group.add_row(
            "Popup Position",
            "Screen corner where brightness popups and flyouts appear.",
            pos_combo
        )
        page.add_widget(b_group)

        # Scheduled Time Adjustments
        page.add_section_header("Scheduled Time Adjustments")
        sched_card = SettingCard()

        sched_top = SettingRow(
            "Time-based Adjustment",
            "Automatically transition screen brightness at designated hours of the day.",
            ModernSwitch(checked=True)
        )
        sched_card.layout().addWidget(sched_top)

        # List of scheduled points
        s_list = QVBoxLayout()
        s_list.setSpacing(6)

        times = [
            ("☀️ Morning (08:00)", "Monitor 1: 85%  •  Monitor 2: 75%"),
            ("⛅ Afternoon (14:00)", "Monitor 1: 100%  •  Monitor 2: 90%"),
            ("🌙 Night (21:30)", "Monitor 1: 30%  •  Monitor 2: 25%"),
        ]

        for label, sub in times:
            entry_frame = QFrame()
            entry_frame.setObjectName("ScheduleItem")
            ef_layout = QHBoxLayout(entry_frame)
            ef_layout.setContentsMargins(12, 8, 12, 8)

            info_layout = QVBoxLayout()
            l1 = QLabel(label)
            l1.setStyleSheet("font-weight: 600; color: #fff;")
            l2 = QLabel(sub)
            l2.setStyleSheet("font-size: 11px; color: #999;")
            info_layout.addWidget(l1)
            info_layout.addWidget(l2)
            ef_layout.addLayout(info_layout)
            ef_layout.addStretch()

            edit_btn = QPushButton("Edit")
            edit_btn.setFixedSize(60, 26)
            ef_layout.addWidget(edit_btn)

            s_list.addWidget(entry_frame)

        add_time_btn = QPushButton("+ Add New Schedule Point")
        add_time_btn.setObjectName("SecondaryButton")
        add_time_btn.setFixedHeight(32)
        s_list.addWidget(add_time_btn)

        sched_card.layout().addLayout(s_list)
        page.add_widget(sched_card)

        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # PAGE 4: Power Saving
    # -----------------------------------------------------------------
    def _build_power_saving_page(self):
        page = ModernPage("Power Saving", "Limit maximum display brightness to conserve energy or reduce eye fatigue on battery.")

        page.add_section_header("Limits & Energy Saver")
        ps_group = CardGroup()
        ps_group.add_row(
            "Enable Power Saving Limits",
            "Cap monitor brightness at maximum configured thresholds when active.",
            ModernSwitch(checked=True)
        )
        ps_group.add_row(
            "Follow Windows Energy Saver",
            "Automatically engage brightness caps whenever Windows enters battery saver.",
            ModernSwitch(checked=True)
        )
        page.add_widget(ps_group)

        page.add_section_header("Maximum Brightness Caps")

        cap_card = SettingCard()

        for mon_name, default_val in [("LG UltraGear 27GN800", 40), ("Dell P2419H", 35)]:
            mon_layout = QVBoxLayout()
            mon_layout.setSpacing(4)

            hdr = QHBoxLayout()
            lbl = QLabel(mon_name)
            lbl.setStyleSheet("font-weight: 600; color: #ffffff;")
            val_lbl = QLabel(f"{default_val}%")
            val_lbl.setStyleSheet("color: #0078d4; font-weight: bold;")
            hdr.addWidget(lbl)
            hdr.addStretch()
            hdr.addWidget(val_lbl)
            mon_layout.addLayout(hdr)

            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(10, 100)
            slider.setValue(default_val)
            slider.valueChanged.connect(lambda v, l=val_lbl: l.setText(f"{v}%"))
            mon_layout.addWidget(slider)

            cap_card.layout().addLayout(mon_layout)
            cap_card.layout().addSpacing(10)

        page.add_widget(cap_card)
        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # PAGE 5: Profiles
    # -----------------------------------------------------------------
    def _build_profiles_page(self):
        page = ModernPage("Profiles", "Automatically adjust brightness per monitor depending on the focused foreground application.")

        page.add_section_header("Automation")
        p_group = CardGroup()
        p_group.add_row(
            "Enable Profiles Listener",
            "Detect active window changes and apply associated display presets.",
            ModernSwitch(checked=True)
        )
        page.add_widget(p_group)

        page.add_section_header("Application Profiles")

        profiles_card = SettingCard()
        p_list = QVBoxLayout()
        p_list.setSpacing(8)

        sample_apps = [
            ("Photoshop.exe", "Adobe Photoshop 2024", "Brightness: 95% • Refresh: 144Hz"),
            ("VLC.exe", "VLC Media Player", "Brightness: 65% • Refresh: 60Hz"),
            ("Code.exe", "Visual Studio Code", "Brightness: 45% • Refresh: 120Hz"),
        ]

        for exe, name, desc in sample_apps:
            item = QFrame()
            item.setObjectName("ScheduleItem")
            i_layout = QHBoxLayout(item)
            i_layout.setContentsMargins(14, 10, 14, 10)

            app_info = QVBoxLayout()
            t1 = QLabel(f"{name} ({exe})")
            t1.setStyleSheet("font-weight: 600; color: #fff;")
            t2 = QLabel(desc)
            t2.setStyleSheet("font-size: 11px; color: #888;")
            app_info.addWidget(t1)
            app_info.addWidget(t2)
            i_layout.addLayout(app_info)
            i_layout.addStretch()

            switch = ModernSwitch(checked=True)
            del_btn = QPushButton("✕")
            del_btn.setFixedSize(28, 28)
            del_btn.setObjectName("IconDangerButton")

            i_layout.addWidget(switch)
            i_layout.addSpacing(6)
            i_layout.addWidget(del_btn)

            p_list.addWidget(item)

        add_prof_btn = QPushButton("+ Add Application Profile")
        add_prof_btn.setObjectName("SecondaryButton")
        add_prof_btn.setFixedHeight(34)
        p_list.addWidget(add_prof_btn)

        profiles_card.layout().addLayout(p_list)
        page.add_widget(profiles_card)

        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # PAGE 6: DDC / CI
    # -----------------------------------------------------------------
    def _build_ddcci_page(self):
        page = ModernPage("DDC / CI", "Hardware monitor communication protocols, VCP capabilities, and contrast controls.")

        page.add_section_header("Protocol Features")
        d_group = CardGroup()
        d_group.add_row(
            "Show Contrast Sliders",
            "Enable experimental hardware contrast slider bars in the tray menu.",
            ModernSwitch(checked=False)
        )
        d_group.add_row(
            "Hardware Polling Delay",
            "Delay in milliseconds between successive DDC/CI commands to prevent bus congestion.",
            QSpinBox()
        )
        page.add_widget(d_group)

        page.add_section_header("Hardware Diagnostics")
        diag_card = SettingCard()
        diag_row = SettingRow(
            "Physical Monitor Probe",
            "Re-scan physical monitors via Windows DDC/CI & WMI subsystem."
        )
        scan_btn = QPushButton("Rescan Monitors")
        scan_btn.setObjectName("SecondaryButton")
        scan_btn.setFixedWidth(130)
        diag_row.layout().addWidget(scan_btn)

        diag_card.layout().addWidget(diag_row)
        page.add_widget(diag_card)

        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # PAGE 7: About
    # -----------------------------------------------------------------
    def _build_about_page(self):
        page = ModernPage("About", "Application information, updates, and community links.")

        about_card = SettingCard()
        a_layout = QVBoxLayout()
        a_layout.setSpacing(12)

        # Big App Banner
        banner_layout = QHBoxLayout()
        icon_lbl = QLabel("☀️")
        icon_lbl.setStyleSheet("font-size: 38px;")
        banner_layout.addWidget(icon_lbl)

        info_box = QVBoxLayout()
        name_lbl = QLabel("MoniTune")
        name_lbl.setStyleSheet("font-size: 20px; font-weight: 700; color: #ffffff;")
        v_lbl = QLabel("Version 0.4.1 (64-bit) • Modern Fluent Edition")
        v_lbl.setStyleSheet("font-size: 12px; color: #888888;")
        info_box.addWidget(name_lbl)
        info_box.addWidget(v_lbl)
        banner_layout.addLayout(info_box)
        banner_layout.addStretch()

        update_btn = QPushButton("Check for Updates")
        update_btn.setObjectName("PrimaryButton")
        update_btn.setFixedSize(140, 32)
        banner_layout.addWidget(update_btn)

        a_layout.addLayout(banner_layout)

        # Separator line
        sep = QFrame()
        sep.setObjectName("CardSeparator")
        sep.setFixedHeight(1)
        a_layout.addWidget(sep)

        # Meta rows
        meta_grid = QVBoxLayout()
        meta_grid.setSpacing(8)

        row1 = QHBoxLayout()
        r1_t = QLabel("Author & License")
        r1_t.setStyleSheet("color: #ccc; font-weight: 500;")
        r1_v = QLabel("ZDAVanO • Open Source (MIT)")
        r1_v.setStyleSheet("color: #888;")
        row1.addWidget(r1_t)
        row1.addStretch()
        row1.addWidget(r1_v)
        meta_grid.addLayout(row1)

        row2 = QHBoxLayout()
        r2_t = QLabel("Repository")
        r2_t.setStyleSheet("color: #ccc; font-weight: 500;")
        r2_v = QLabel("<a href='https://github.com/ZDAVanO/MoniTune' style='color: #0078d4; text-decoration: none;'>github.com/ZDAVanO/MoniTune</a>")
        r2_v.setOpenExternalLinks(True)
        row2.addWidget(r2_t)
        row2.addStretch()
        row2.addWidget(r2_v)
        meta_grid.addLayout(row2)

        a_layout.addLayout(meta_grid)

        about_card.layout().addLayout(a_layout)
        page.add_widget(about_card)

        self.stack.addWidget(page)

    # -----------------------------------------------------------------
    # Windows 11 QSS Stylesheet
    # -----------------------------------------------------------------
    def _apply_styles(self):
        style = """
        /* Main Window & Typography */
        QMainWindow {
            background-color: #1e1e1e;
        }
        QWidget {
            font-family: 'Segoe UI Variable', 'Segoe UI', -apple-system, sans-serif;
            color: #e0e0e0;
            font-size: 13px;
        }

        /* Left Navigation Sidebar */
        #Sidebar {
            background-color: #181818;
        }
        #BrandTitle {
            font-size: 15px;
            font-weight: 700;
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
        #SidebarFooterHint {
            color: #666666;
            font-size: 11px;
            padding: 4px;
        }

        /* Nav List Items */
        #NavList {
            background-color: transparent;
            border: none;
            outline: none;
        }
        #NavList::item {
            color: #cccccc;
            border-radius: 6px;
            padding-left: 6px;
            margin-bottom: 2px;
        }
        #NavList::item:hover {
            background-color: rgba(255, 255, 255, 0.05);
            color: #ffffff;
        }
        #NavList::item:selected {
            background-color: rgba(255, 255, 255, 0.08);
            color: #0078d4;
            font-weight: 600;
            border-left: 3px solid #0078d4;
        }

        /* Separator Lines */
        #VerticalSeparator {
            background-color: #2b2b2b;
            border: none;
        }
        #CardSeparator {
            background-color: rgba(255, 255, 255, 0.06);
            border: none;
        }

        /* Page Background & ScrollArea */
        #ModernPageScroll {
            background-color: #1e1e1e;
            border: none;
        }
        #ModernPageOuter {
            background-color: #1e1e1e;
        }

        /* Page Headers */
        #PageTitle {
            font-size: 24px;
            font-weight: 700;
            color: #ffffff;
        }
        #PageSubtitle {
            font-size: 13px;
            color: #8c8c8c;
            line-height: 1.4;
        }
        #SectionHeader {
            font-size: 14px;
            font-weight: 600;
            color: #ffffff;
            margin-top: 6px;
        }

        /* Cards (Windows 11 Surface) */
        #SettingCard, #CardGroup {
            background-color: #262626;
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 8px;
        }
        #ScheduleItem {
            background-color: #2a2a2a;
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 6px;
        }

        /* Row Titles & Descriptions */
        #SettingRowTitle {
            font-size: 13px;
            font-weight: 500;
            color: #ffffff;
        }
        #SettingRowDescr {
            font-size: 12px;
            color: #8e8e8e;
        }

        /* ComboBox */
        QComboBox {
            background-color: #2d2d2d;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 5px;
            padding: 4px 12px;
            min-width: 140px;
            color: #ffffff;
        }
        QComboBox:hover {
            background-color: #333333;
            border-color: rgba(255, 255, 255, 0.2);
        }
        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        QComboBox QAbstractItemView {
            background-color: #2a2a2a;
            border: 1px solid #3c3c3c;
            selection-background-color: #0078d4;
            color: #ffffff;
            outline: none;
            padding: 4px;
            border-radius: 6px;
        }

        /* SpinBox */
        QSpinBox {
            background-color: #2d2d2d;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 5px;
            padding: 4px 8px;
            color: #ffffff;
        }

        /* CheckBox */
        QCheckBox {
            spacing: 8px;
            color: #cccccc;
        }
        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border-radius: 4px;
            border: 1px solid #4a4a4a;
            background-color: #2d2d2d;
        }
        QCheckBox::indicator:hover {
            border-color: #666666;
        }
        QCheckBox::indicator:checked {
            background-color: #0078d4;
            border-color: #0078d4;
        }

        /* Sliders */
        QSlider::groove:horizontal {
            height: 4px;
            background: #3a3a3a;
            border-radius: 2px;
        }
        QSlider::sub-page:horizontal {
            background: #0078d4;
            border-radius: 2px;
        }
        QSlider::handle:horizontal {
            background: #ffffff;
            border: 2px solid #0078d4;
            width: 16px;
            margin-top: -6px;
            margin-bottom: -6px;
            border-radius: 8px;
        }
        QSlider::handle:horizontal:hover {
            background: #0078d4;
            border: 2px solid #ffffff;
        }

        /* Progress Bar */
        QProgressBar {
            background-color: #333333;
            border: none;
            border-radius: 2px;
        }
        QProgressBar::chunk {
            background-color: #0078d4;
            border-radius: 2px;
        }

        /* Buttons */
        QPushButton {
            background-color: #2d2d2d;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 6px;
            color: #ffffff;
            padding: 5px 14px;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: #383838;
            border-color: rgba(255, 255, 255, 0.2);
        }
        QPushButton:pressed {
            background-color: #242424;
        }

        #PrimaryButton {
            background-color: #0078d4;
            border: 1px solid #0078d4;
            color: #ffffff;
            font-weight: 600;
        }
        #PrimaryButton:hover {
            background-color: #1084d8;
        }

        #SecondaryButton {
            background-color: rgba(255, 255, 255, 0.04);
            border: 1px dashed rgba(255, 255, 255, 0.15);
            color: #0078d4;
            font-weight: 500;
        }
        #SecondaryButton:hover {
            background-color: rgba(255, 255, 255, 0.07);
            border-color: #0078d4;
        }

        #IconDangerButton {
            background-color: transparent;
            border: none;
            color: #888888;
            font-size: 13px;
        }
        #IconDangerButton:hover {
            background-color: #442222;
            color: #ff5555;
            border-radius: 4px;
        }

        /* Modern Scrollbars */
        QScrollBar:vertical {
            background: transparent;
            width: 8px;
            margin: 0;
        }
        QScrollBar::handle:vertical {
            background: #3c3c3c;
            min-height: 24px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical:hover {
            background: #555555;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0;
        }
        """
        self.setStyleSheet(style)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ModernSettingsPrototype()
    window.show()
    sys.exit(app.exec())
