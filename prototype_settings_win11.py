"""
MoniTune - Modern Settings Window Skeleton (Windows 11 Unified Canvas)
======================================================================

Key design properties:
1. Unified Canvas (like native Windows 11 Settings):
   - Sidebar has NO distinct background color and NO separator line.
   - The entire window shares the exact same continuous Mica surface.
   - Navigation items sit directly on the window canvas with subtle pill selection.

2. Minimal styling & zero boilerplate:
   - Uses PySide default palette & neutral alpha styling (rgba(128, 128, 128, ...))
     that automatically looks correct in both Dark and Light themes.
   - No individual element hardcoded colors to maintain.

3. Live Theme & Mica Integration:
   - Synchronizes DWM Mica backdrop & titlebar mode (Dark / Light).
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
    Modern Settings Window with unified Windows 11 background:
    - Sidebar and content share the exact same continuous canvas.
    - No separator line.
    - Automatic neutral styling for both Dark & Light themes.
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

        # Enable translucency so Windows 11 Mica backdrop is continuous across the window
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        central_widget = QWidget()
        central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(12)

        # -------------------------------------------------------------
        # 1. Left Sidebar (Unified Canvas - No separate background)
        # -------------------------------------------------------------
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(200)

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
        # Notice: NO separator line between sidebar and content area!
        # -------------------------------------------------------------
        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentStack")
        root_layout.addWidget(self.stack, 1)

        self._build_tabs()

        self.nav_list.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav_list.setCurrentRow(0)

        # Apply initial theme
        self.set_theme(self.theme)

    def showEvent(self, event):
        super().showEvent(event)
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
    # Unified Theme Management (Minimal CSS, No Hardcoded Boilerplate)
    # -----------------------------------------------------------------
    def _toggle_theme(self):
        new_theme = "Light" if self.theme == "Dark" else "Dark"
        self.set_theme(new_theme)

    def set_theme(self, theme_name: str):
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
            padding-left: 12px;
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
    window = SettingsWindowModern(initial_theme="Dark")
    window.show()
    sys.exit(app.exec())
