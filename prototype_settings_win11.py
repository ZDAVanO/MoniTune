"""
MoniTune - Modern Settings Window Skeleton & Architectural Template
===================================================================

This module provides a clean, production-ready skeleton for MoniTune's modern
settings interface using pure PySide6. It replaces the legacy top QTabWidget
with a modern vertical sidebar navigation rail and centered responsive pages.

KEY ARCHITECTURAL CONCEPTS FOR DEVELOPERS & AGENTS:
--------------------------------------------------
1. Layout Structure:
   - Root: Horizontal layout (Sidebar [200px] + 1px Separator + QStackedWidget [Stretch=1]).
   - Left Sidebar: QListWidget acting as vertical tabs (no emojis, no scrollbars, auto-height).
   - Right Content: QStackedWidget switching pages synced via QListWidget.currentRowChanged.

2. Drop-in Replacement for Legacy 'ScrollableTab':
   - `ModernTab` serves as a direct drop-in replacement for `ScrollableTab`.
   - Any existing MoniTune setting widget (SettingFrame, SettingToggleFrame, etc.)
     can be added directly via: `tab.layout_.addWidget(existing_widget)`.

3. Centering & Responsive Width:
   - Each page is a QScrollArea with an outer horizontal layout.
   - Left stretch (1) + Container (stretch 100, max-width 680px) + Right stretch (1).
   - On widescreen / maximized windows: The container is strictly centered at 680px.
   - On small / resized windows: The container shrinks smoothly alongside the window,
     preventing content from being clipped horizontally.

4. How to add a new tab:
   a) Add the tab name to `TABS = ["General", "Refresh Rate", ...]`
   b) Instantiate `tab = ModernTab(title="Tab Name", subtitle="Optional description")`
   c) Populate widgets using `tab.layout_.addWidget(...)`
   d) Add to stack: `self.stack.addWidget(tab)`
"""

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QScrollArea, QFrame, QStackedWidget, QListWidget,
    QListWidgetItem, QSizePolicy
)
from PySide6.QtCore import Qt, QSize


# MARK: ModernTab (Reusable Responsive Page Container)
class ModernTab(QScrollArea):
    """
    Drop-in replacement for MoniTune's legacy ScrollableTab.

    Usage:
        tab = ModernTab("Brightness", "Tune display brightness levels.")
        tab.layout_.addWidget(SettingFrame(...))
        tab.layout_.addWidget(SettingToggleFrame(...))
    """
    def __init__(self, title: str, subtitle: str = None, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("TabScrollArea")

        # Suppress horizontal scrollbar; let vertical scroll appear only if height exceeds viewport
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        outer_widget = QWidget()
        outer_widget.setObjectName("TabOuterWidget")
        outer_layout = QHBoxLayout(outer_widget)
        outer_layout.setContentsMargins(18, 18, 18, 20)

        # 1. Left stretch space to push container to center
        outer_layout.addStretch(1)

        # 2. Main content container:
        #    - maximumWidth(680) keeps it readable on ultra-wide screens
        #    - Expanding size policy allows it to shrink smoothly when the window is squeezed
        self.container = QWidget()
        self.container.setMaximumWidth(680)
        self.container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.container.setObjectName("TabContainer")

        # Public layout compatible with existing `ScrollableTab.layout_`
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

        # Stretch factor of 100 ensures container expands up to 680px before side stretches take over
        outer_layout.addWidget(self.container, 100, Qt.AlignmentFlag.AlignTop)

        # 3. Right stretch space to push container from the right
        outer_layout.addStretch(1)

        self.setWidget(outer_widget)

    def add_widget(self, widget: QWidget):
        """Helper to append a widget to the page content layout."""
        self.layout_.addWidget(widget)

    def add_section_title(self, text: str):
        """Helper to insert a section header label."""
        lbl = QLabel(text)
        lbl.setObjectName("SectionTitle")
        self.layout_.addSpacing(8)
        self.layout_.addWidget(lbl)


# MARK: Main Settings Window Skeleton
class SettingsWindowModern(QMainWindow):
    """
    Main Modern Settings Window skeleton.
    Provides sidebar tab navigation linked to a QStackedWidget of ModernTab pages.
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

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Settings")
        self.resize(900, 620)

        # Compact minimum size: window can shrink without clipping content
        self.setMinimumSize(680, 420)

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

        # Explicitly turn off both scrollbars
        self.nav_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        item_height = 36
        for name, _ in self.TABS:
            item = QListWidgetItem(name)
            item.setSizeHint(QSize(0, item_height))
            self.nav_list.addItem(item)

        # Fixed height fits all items exactly without vertical scrolling
        total_list_height = len(self.TABS) * item_height + 6
        self.nav_list.setFixedHeight(total_list_height)

        sidebar_layout.addWidget(self.nav_list)
        sidebar_layout.addStretch(1)  # Absorbs empty space below tabs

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

        # Build clean skeleton pages
        self._build_tabs()

        # Connect sidebar selection to page switching
        self.nav_list.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav_list.setCurrentRow(0)

        self._apply_styles()

    def _build_tabs(self):
        """
        Instantiate ModernTab pages and add to QStackedWidget.
        In the real settings_window.py, you will populate each tab's
        `tab.layout_.addWidget(...)` with MoniTune's existing SettingFrame components.
        """
        for name, subtitle in self.TABS:
            tab = ModernTab(title=name, subtitle=subtitle)

            # Minimal placeholder card demonstrating where existing widgets will be placed
            placeholder_card = QFrame()
            placeholder_card.setObjectName("SettingCardPlaceholder")
            card_layout = QVBoxLayout(placeholder_card)
            card_layout.setContentsMargins(14, 14, 14, 14)

            label = QLabel(f"Content for '{name}' tab.\nPlug existing MoniTune SettingFrames here via tab.layout_.addWidget(...)")
            label.setStyleSheet("color: #888888; font-size: 13px; line-height: 1.4;")
            card_layout.addWidget(label)

            tab.layout_.addWidget(placeholder_card)
            self.stack.addWidget(tab)

    # -----------------------------------------------------------------
    # Minimal QSS Stylesheet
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

        /* Sidebar: Clean Dark Background */
        #Sidebar {
            background-color: #181818;
        }
        #BrandTitle {
            font-size: 15px;
            font-weight: bold;
            color: #ffffff;
            padding-left: 8px;
        }
        #SidebarSeparator {
            background-color: #2b2b2b;
            border: none;
        }

        /* Nav List: Pure text tabs with simple lighter background on selection */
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
            background-color: #232323;
            color: #ffffff;
        }
        #NavList::item:selected {
            background-color: #2d2d2d;
            color: #ffffff;
            font-weight: 600;
        }

        /* Content Area Background */
        #TabScrollArea, #TabOuterWidget {
            background-color: #1e1e1e;
            border: none;
        }

        /* Page Headers */
        #PageTitle {
            font-size: 20px;
            font-weight: bold;
            color: #ffffff;
        }
        #PageSubtitle {
            font-size: 12px;
            color: #888888;
        }
        #SectionTitle {
            font-size: 12px;
            font-weight: 600;
            color: #888888;
        }

        /* Placeholder Card */
        #SettingCardPlaceholder {
            background-color: #262626;
            border: 1px dashed #3a3a3a;
            border-radius: 6px;
        }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SettingsWindowModern()
    window.show()
    sys.exit(app.exec())
