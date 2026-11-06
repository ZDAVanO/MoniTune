"""
MoniTune - Modern Settings Window Skeleton with Windows 11 Mica & Themes
========================================================================

This module provides a production-ready skeleton for MoniTune's modern
settings interface using pure PySide6 with native Windows 11 Mica effect
and full Light / Dark theme support.

HOW MICA & THEMES INTERACT:
---------------------------
1. What Mica does:
   - Windows Desktop Window Manager (DWM) paints the blurred, tinted desktop
     wallpaper directly onto the window canvas (`DWMWA_SYSTEMBACKDROP_TYPE = 38`).
   - `DWMWA_USE_IMMERSIVE_DARK_MODE = 20` informs Windows whether to tint the Mica
     backdrop dark or light, and colors the titlebar accordingly.

2. Why the app still needs Light/Dark stylesheets:
   - Mica ONLY tints the background canvas. It does NOT style your UI elements.
   - You must still switch font colors, card backgrounds, and borders between
     Light and Dark modes so text remains contrast-compliant and readable.

3. Reusability:
   - `ModernTab` is a drop-in replacement for MoniTune's legacy `ScrollableTab`.
   - Existing widgets can be added directly via `tab.layout_.addWidget(...)`.
   - `set_theme("Dark" | "Light")` switches the theme and updates the Mica backdrop.
"""

import sys
import ctypes
from ctypes import c_int, byref, Structure

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QScrollArea, QFrame, QStackedWidget, QListWidget,
    QListWidgetItem, QSizePolicy
)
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

        # 2. Set System Backdrop Type: 2 = Mica, 3 = Acrylic, 4 = Mica Alt (Tabbed)
        DWMWA_SYSTEMBACKDROP_TYPE = 38
        backdrop = c_int(2)  # Mica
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
        outer_layout.setContentsMargins(18, 18, 18, 20)

        # Left stretch for horizontal centering
        outer_layout.addStretch(1)

        # Main content container:
        # Capped at 680px for widescreen readability, shrinks smoothly on small screens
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

        self.layout_.addSpacing(6)

        # Center container
        outer_layout.addWidget(self.container, 100, Qt.AlignmentFlag.AlignTop)

        # Right stretch for horizontal centering
        outer_layout.addStretch(1)

        self.setWidget(outer_widget)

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
    Main Modern Settings Window skeleton supporting:
    - Vertical Sidebar Navigation
    - Windows 11 Native Mica effect
    - Live Dark & Light theme switching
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

    def __init__(self, initial_theme: str = "Dark"):
        super().__init__()
        self.theme = initial_theme  # "Dark" or "Light"

        self.setWindowTitle("Settings")
        self.resize(900, 620)
        self.setMinimumSize(680, 420)

        # Enable translucency so Windows 11 Mica backdrop shows through
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        central_widget = QWidget()
        central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # -------------------------------------------------------------
        # 1. Left Sidebar Navigation
        # -------------------------------------------------------------
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(200)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 14, 8, 14)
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

        # Interactive Theme Toggle Button to test both Dark & Light themes live
        self.theme_toggle_btn = QPushButton("Toggle Light / Dark")
        self.theme_toggle_btn.setObjectName("ThemeToggleButton")
        self.theme_toggle_btn.clicked.connect(self._toggle_theme)
        sidebar_layout.addWidget(self.theme_toggle_btn)

        root_layout.addWidget(sidebar)

        # 1px Vertical Separator Line between Sidebar and Content
        sep = QFrame()
        sep.setObjectName("SidebarSeparator")
        sep.setFixedWidth(1)
        root_layout.addWidget(sep)

        # -------------------------------------------------------------
        # 2. Right Content Stack (QStackedWidget)
        # -------------------------------------------------------------
        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentStack")
        root_layout.addWidget(self.stack, 1)

        self._build_tabs()

        self.nav_list.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav_list.setCurrentRow(0)

        # Apply initial theme & Mica backdrop
        self.set_theme(self.theme)

    def showEvent(self, event):
        super().showEvent(event)
        # Ensure Mica is refreshed once the window handle is visible
        apply_windows_mica(self, is_dark=(self.theme == "Dark"))

    def _build_tabs(self):
        """Instantiate ModernTab pages."""
        for name, subtitle in self.TABS:
            tab = ModernTab(title=name, subtitle=subtitle)

            placeholder_card = QFrame()
            placeholder_card.setObjectName("SettingCardPlaceholder")
            card_layout = QVBoxLayout(placeholder_card)
            card_layout.setContentsMargins(14, 14, 14, 14)

            label = QLabel(
                f"Content for '{name}' tab.\n"
                f"Plug existing MoniTune SettingFrames here via tab.layout_.addWidget(...)"
            )
            label.setObjectName("PlaceholderLabel")
            card_layout.addWidget(label)

            tab.layout_.addWidget(placeholder_card)
            self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Theme Switching & Mica Integration
    # -----------------------------------------------------------------
    def _toggle_theme(self):
        new_theme = "Light" if self.theme == "Dark" else "Dark"
        self.set_theme(new_theme)

    def set_theme(self, theme_name: str):
        """
        Switches the application theme ('Dark' or 'Light'), updates
        the stylesheet, and instructs DWM to update the Mica canvas.
        """
        self.theme = theme_name
        is_dark = (self.theme == "Dark")

        # Apply Windows 11 DWM Mica & titlebar mode
        apply_windows_mica(self, is_dark=is_dark)

        # Apply theme stylesheet
        if is_dark:
            self._apply_dark_theme()
        else:
            self._apply_light_theme()

    def _apply_dark_theme(self):
        self.setStyleSheet("""
        /* Window & Translucent Canvas for Dark Mica */
        QMainWindow, #CentralWidget, #TabScrollArea, #TabOuterWidget, #ContentStack {
            background-color: transparent;
        }
        QWidget {
            font-family: 'Segoe UI', -apple-system, sans-serif;
            color: #dcdcdc;
            font-size: 13px;
        }

        /* Sidebar: Translucent dark tint allowing Mica to blur through */
        #Sidebar {
            background-color: rgba(20, 20, 20, 0.45);
        }
        #BrandTitle {
            font-size: 15px;
            font-weight: bold;
            color: #ffffff;
            padding-left: 8px;
        }
        #SidebarSeparator {
            background-color: rgba(255, 255, 255, 0.08);
            border: none;
        }

        /* Nav List Items */
        #NavList {
            background-color: transparent;
            border: none;
            outline: none;
        }
        #NavList::item {
            color: #a8a8a8;
            border-radius: 5px;
            padding-left: 10px;
        }
        #NavList::item:hover {
            background-color: rgba(255, 255, 255, 0.05);
            color: #ffffff;
        }
        #NavList::item:selected {
            background-color: rgba(255, 255, 255, 0.08);
            color: #ffffff;
            font-weight: 600;
        }

        /* Headers */
        #PageTitle {
            font-size: 20px;
            font-weight: bold;
            color: #ffffff;
        }
        #PageSubtitle {
            font-size: 12px;
            color: #8c8c8c;
        }
        #SectionTitle {
            font-size: 12px;
            font-weight: 600;
            color: #8c8c8c;
        }

        /* Placeholder / Setting Cards */
        #SettingCardPlaceholder {
            background-color: rgba(255, 255, 255, 0.04);
            border: 1px dashed rgba(255, 255, 255, 0.12);
            border-radius: 6px;
        }
        #PlaceholderLabel {
            color: #888888;
            font-size: 13px;
        }

        /* Toggle Button */
        #ThemeToggleButton {
            background-color: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 4px;
            color: #dcdcdc;
            padding: 5px;
            font-size: 12px;
        }
        #ThemeToggleButton:hover {
            background-color: rgba(255, 255, 255, 0.1);
        }
        """)

    def _apply_light_theme(self):
        self.setStyleSheet("""
        /* Window & Translucent Canvas for Light Mica */
        QMainWindow, #CentralWidget, #TabScrollArea, #TabOuterWidget, #ContentStack {
            background-color: transparent;
        }
        QWidget {
            font-family: 'Segoe UI', -apple-system, sans-serif;
            color: #1a1a1a;
            font-size: 13px;
        }

        /* Sidebar: Translucent light tint allowing Mica to blur through */
        #Sidebar {
            background-color: rgba(245, 245, 245, 0.50);
        }
        #BrandTitle {
            font-size: 15px;
            font-weight: bold;
            color: #111111;
            padding-left: 8px;
        }
        #SidebarSeparator {
            background-color: rgba(0, 0, 0, 0.08);
            border: none;
        }

        /* Nav List Items */
        #NavList {
            background-color: transparent;
            border: none;
            outline: none;
        }
        #NavList::item {
            color: #555555;
            border-radius: 5px;
            padding-left: 10px;
        }
        #NavList::item:hover {
            background-color: rgba(0, 0, 0, 0.04);
            color: #111111;
        }
        #NavList::item:selected {
            background-color: rgba(0, 0, 0, 0.07);
            color: #000000;
            font-weight: 600;
        }

        /* Headers */
        #PageTitle {
            font-size: 20px;
            font-weight: bold;
            color: #111111;
        }
        #PageSubtitle {
            font-size: 12px;
            color: #666666;
        }
        #SectionTitle {
            font-size: 12px;
            font-weight: 600;
            color: #666666;
        }

        /* Placeholder / Setting Cards */
        #SettingCardPlaceholder {
            background-color: rgba(255, 255, 255, 0.65);
            border: 1px dashed rgba(0, 0, 0, 0.15);
            border-radius: 6px;
        }
        #PlaceholderLabel {
            color: #666666;
            font-size: 13px;
        }

        /* Toggle Button */
        #ThemeToggleButton {
            background-color: rgba(0, 0, 0, 0.04);
            border: 1px solid rgba(0, 0, 0, 0.12);
            border-radius: 4px;
            color: #222222;
            padding: 5px;
            font-size: 12px;
        }
        #ThemeToggleButton:hover {
            background-color: rgba(0, 0, 0, 0.08);
        }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    # Starts in Dark theme by default; can be toggled via the button
    window = SettingsWindowModern(initial_theme="Dark")
    window.show()
    sys.exit(app.exec())
