"""
Modern Theme System - Catppuccin Mocha + Glassmorphism
Stunning dark theme with smooth gradients and glass effects
"""

from dataclasses import dataclass
from typing import Dict
from PyQt6.QtGui import QColor, QPalette, QFont
from PyQt6.QtWidgets import QApplication


@dataclass
class CatppuccinMocha:
    """Catppuccin Mocha color palette - Beautiful dark theme"""

    # Base colors
    base = "#1e1e2e"       # Main background
    mantle = "#181825"     # Darker background
    crust = "#11111b"      # Darkest background

    # Surface colors
    surface0 = "#313244"   # Cards, elevated surfaces
    surface1 = "#45475a"   # Hover states
    surface2 = "#585b70"   # Active states

    # Overlay colors
    overlay0 = "#6c7086"   # Subtle text
    overlay1 = "#7f849c"   # Muted text
    overlay2 = "#9399b2"   # Secondary text

    # Text colors
    text = "#cdd6f4"       # Primary text
    subtext0 = "#a6adc8"   # Secondary text
    subtext1 = "#bac2de"   # Tertiary text

    # Accent colors
    rosewater = "#f5e0dc"
    flamingo = "#f2cdcd"
    pink = "#f5c2e7"
    mauve = "#cba6f7"      # Primary accent (purple)
    red = "#f38ba8"        # Error/danger
    maroon = "#eba0ac"
    peach = "#fab387"      # Warning
    yellow = "#f9e2af"     # Highlight
    green = "#a6e3a1"      # Success
    teal = "#94e2d5"       # Info
    sky = "#89dceb"
    sapphire = "#74c7ec"
    blue = "#89b4fa"       # Links, primary actions
    lavender = "#b4befe"   # Secondary accent


class GlassmorphismStyles:
    """Glassmorphism CSS styles for PyQt6"""

    @staticmethod
    def get_glass_card(
        bg_opacity: float = 0.1,
        blur: bool = True,
        border_opacity: float = 0.2,
        radius: int = 16
    ) -> str:
        """Generate glass card style"""
        return f"""
            background: rgba(49, 50, 68, {bg_opacity});
            border: 1px solid rgba(205, 214, 244, {border_opacity});
            border-radius: {radius}px;
        """

    @staticmethod
    def get_glass_button(
        bg_color: str = CatppuccinMocha.mauve,
        text_color: str = CatppuccinMocha.crust,
        hover_color: str = CatppuccinMocha.lavender
    ) -> str:
        """Generate glass button style"""
        return f"""
            QPushButton {{
                background: {bg_color};
                color: {text_color};
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background: {hover_color};
            }}
            QPushButton:pressed {{
                background: {bg_color};
                padding-top: 14px;
                padding-bottom: 10px;
            }}
            QPushButton:disabled {{
                background: {CatppuccinMocha.surface0};
                color: {CatppuccinMocha.overlay0};
            }}
        """

    @staticmethod
    def get_glass_input() -> str:
        """Generate glass input style"""
        return f"""
            QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
                background: rgba(49, 50, 68, 0.5);
                color: {CatppuccinMocha.text};
                border: 2px solid rgba(205, 214, 244, 0.1);
                border-radius: 10px;
                padding: 10px 15px;
                font-size: 14px;
                selection-background-color: {CatppuccinMocha.mauve};
            }}
            QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
                border: 2px solid {CatppuccinMocha.mauve};
                background: rgba(49, 50, 68, 0.7);
            }}
            QLineEdit::placeholder {{
                color: {CatppuccinMocha.overlay0};
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 10px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {CatppuccinMocha.text};
            }}
            QComboBox QAbstractItemView {{
                background: {CatppuccinMocha.surface0};
                color: {CatppuccinMocha.text};
                border: 1px solid {CatppuccinMocha.surface1};
                border-radius: 8px;
                selection-background-color: {CatppuccinMocha.mauve};
            }}
        """


class AppTheme:
    """Complete application theme with Catppuccin Mocha"""

    @staticmethod
    def apply_modern_style(app: QApplication, dark_mode: bool = True):
        """Apply the complete modern theme to the application"""
        c = CatppuccinMocha

        # Set application font
        font = QFont("Segoe UI", 10)
        app.setFont(font)

        # Complete stylesheet
        stylesheet = f"""
            /* === GLOBAL STYLES === */
            QMainWindow, QWidget {{
                background-color: {c.base};
                color: {c.text};
                font-family: 'Segoe UI', 'Cairo', 'Tahoma', sans-serif;
            }}

            /* === SCROLLBARS === */
            QScrollBar:vertical {{
                background: {c.mantle};
                width: 12px;
                border-radius: 6px;
                margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {c.surface1};
                border-radius: 6px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {c.surface2};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
            QScrollBar:horizontal {{
                background: {c.mantle};
                height: 12px;
                border-radius: 6px;
            }}
            QScrollBar::handle:horizontal {{
                background: {c.surface1};
                border-radius: 6px;
                min-width: 30px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: {c.surface2};
            }}

            /* === TAB WIDGET === */
            QTabWidget::pane {{
                background: {c.surface0};
                border: 1px solid {c.surface1};
                border-radius: 12px;
                margin-top: -1px;
            }}
            QTabBar {{
                background: transparent;
            }}
            QTabBar::tab {{
                background: {c.mantle};
                color: {c.subtext0};
                padding: 12px 24px;
                margin-right: 4px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                font-weight: 500;
            }}
            QTabBar::tab:selected {{
                background: {c.mauve};
                color: {c.crust};
                font-weight: bold;
            }}
            QTabBar::tab:hover:!selected {{
                background: {c.surface0};
                color: {c.text};
            }}

            /* === GROUP BOX === */
            QGroupBox {{
                background: rgba(49, 50, 68, 0.5);
                border: 1px solid rgba(205, 214, 244, 0.1);
                border-radius: 12px;
                margin-top: 20px;
                padding-top: 15px;
                font-weight: bold;
                color: {c.mauve};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: {c.mauve};
            }}

            /* === INPUTS === */
            {GlassmorphismStyles.get_glass_input()}

            /* === DATE/TIME EDITORS === */
            QDateEdit, QTimeEdit {{
                background: rgba(49, 50, 68, 0.5);
                color: {c.text};
                border: 2px solid rgba(205, 214, 244, 0.1);
                border-radius: 10px;
                padding: 10px 15px;
            }}
            QDateEdit:focus, QTimeEdit:focus {{
                border: 2px solid {c.mauve};
            }}
            QCalendarWidget {{
                background: {c.surface0};
                color: {c.text};
            }}
            QCalendarWidget QToolButton {{
                background: {c.surface1};
                color: {c.text};
                border-radius: 5px;
                padding: 5px;
            }}
            QCalendarWidget QToolButton:hover {{
                background: {c.mauve};
                color: {c.crust};
            }}

            /* === BUTTONS === */
            QPushButton {{
                background: {c.mauve};
                color: {c.crust};
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background: {c.lavender};
            }}
            QPushButton:pressed {{
                background: {c.blue};
            }}
            QPushButton:disabled {{
                background: {c.surface0};
                color: {c.overlay0};
            }}
            QPushButton#dangerBtn {{
                background: {c.red};
            }}
            QPushButton#dangerBtn:hover {{
                background: {c.maroon};
            }}
            QPushButton#successBtn {{
                background: {c.green};
                color: {c.crust};
            }}
            QPushButton#successBtn:hover {{
                background: {c.teal};
            }}
            QPushButton#ghostBtn {{
                background: transparent;
                color: {c.text};
                border: 1px solid {c.surface1};
            }}
            QPushButton#ghostBtn:hover {{
                background: {c.surface0};
            }}

            /* === TABLES === */
            QTableWidget {{
                background: rgba(49, 50, 68, 0.3);
                color: {c.text};
                border: 1px solid rgba(205, 214, 244, 0.1);
                border-radius: 12px;
                gridline-color: rgba(205, 214, 244, 0.05);
                selection-background-color: rgba(203, 166, 247, 0.3);
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid rgba(205, 214, 244, 0.05);
            }}
            QTableWidget::item:selected {{
                background: rgba(203, 166, 247, 0.3);
                color: {c.text};
            }}
            QTableWidget::item:hover {{
                background: rgba(205, 214, 244, 0.05);
            }}
            QHeaderView::section {{
                background: {c.surface0};
                color: {c.text};
                padding: 12px;
                border: none;
                border-bottom: 2px solid {c.mauve};
                font-weight: bold;
            }}

            /* === LABELS === */
            QLabel {{
                color: {c.text};
            }}
            QLabel#title {{
                font-size: 28px;
                font-weight: bold;
                color: {c.text};
            }}
            QLabel#subtitle {{
                font-size: 16px;
                color: {c.subtext0};
            }}
            QLabel#accent {{
                color: {c.mauve};
                font-weight: bold;
            }}
            QLabel#success {{
                color: {c.green};
            }}
            QLabel#warning {{
                color: {c.peach};
            }}
            QLabel#error {{
                color: {c.red};
            }}

            /* === CHECKBOX & RADIO === */
            QCheckBox {{
                color: {c.text};
                spacing: 10px;
            }}
            QCheckBox::indicator {{
                width: 22px;
                height: 22px;
                border-radius: 6px;
                border: 2px solid {c.surface1};
                background: {c.surface0};
            }}
            QCheckBox::indicator:hover {{
                border-color: {c.mauve};
            }}
            QCheckBox::indicator:checked {{
                background: {c.mauve};
                border-color: {c.mauve};
            }}
            QRadioButton {{
                color: {c.text};
                spacing: 10px;
            }}
            QRadioButton::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 10px;
                border: 2px solid {c.surface1};
                background: {c.surface0};
            }}
            QRadioButton::indicator:checked {{
                background: {c.mauve};
                border-color: {c.mauve};
            }}

            /* === PROGRESS BAR === */
            QProgressBar {{
                background: {c.surface0};
                border: none;
                border-radius: 8px;
                height: 16px;
                text-align: center;
                color: {c.text};
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {c.mauve}, stop:1 {c.blue});
                border-radius: 8px;
            }}

            /* === SLIDER === */
            QSlider::groove:horizontal {{
                background: {c.surface0};
                height: 8px;
                border-radius: 4px;
            }}
            QSlider::handle:horizontal {{
                background: {c.mauve};
                width: 20px;
                height: 20px;
                margin: -6px 0;
                border-radius: 10px;
            }}
            QSlider::handle:horizontal:hover {{
                background: {c.lavender};
            }}

            /* === TOOLTIP === */
            QToolTip {{
                background: {c.surface0};
                color: {c.text};
                border: 1px solid {c.surface1};
                border-radius: 8px;
                padding: 8px 12px;
            }}

            /* === MENU === */
            QMenu {{
                background: {c.surface0};
                color: {c.text};
                border: 1px solid {c.surface1};
                border-radius: 10px;
                padding: 8px;
            }}
            QMenu::item {{
                padding: 10px 30px 10px 20px;
                border-radius: 6px;
            }}
            QMenu::item:selected {{
                background: {c.mauve};
                color: {c.crust};
            }}
            QMenu::separator {{
                height: 1px;
                background: {c.surface1};
                margin: 5px 10px;
            }}

            /* === DIALOG === */
            QDialog {{
                background: {c.base};
            }}
            QMessageBox {{
                background: {c.base};
            }}
            QMessageBox QLabel {{
                color: {c.text};
            }}

            /* === SCROLL AREA === */
            QScrollArea {{
                background: transparent;
                border: none;
            }}
            QScrollArea > QWidget > QWidget {{
                background: transparent;
            }}

            /* === FRAME === */
            QFrame#card {{
                background: rgba(49, 50, 68, 0.5);
                border: 1px solid rgba(205, 214, 244, 0.1);
                border-radius: 16px;
            }}
            QFrame#card:hover {{
                background: rgba(49, 50, 68, 0.7);
                border-color: rgba(203, 166, 247, 0.3);
            }}

            /* === SPLITTER === */
            QSplitter::handle {{
                background: {c.surface1};
            }}
            QSplitter::handle:hover {{
                background: {c.mauve};
            }}

            /* === STATUS BAR === */
            QStatusBar {{
                background: {c.mantle};
                color: {c.subtext0};
            }}
        """

        app.setStyleSheet(stylesheet)

    @staticmethod
    def get_gradient_background() -> str:
        """Get CSS for gradient background"""
        c = CatppuccinMocha
        return f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {c.crust},
                stop:0.5 {c.base},
                stop:1 {c.mantle}
            );
        """

    @staticmethod
    def get_accent_gradient() -> str:
        """Get CSS for accent gradient"""
        c = CatppuccinMocha
        return f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:0,
                stop:0 {c.mauve},
                stop:1 {c.blue}
            );
        """


# Color utility functions
def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> str:
    """Convert hex color to rgba string"""
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def get_contrast_color(bg_color: str) -> str:
    """Get contrasting text color for a background"""
    hex_color = bg_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return CatppuccinMocha.crust if luminance > 0.5 else CatppuccinMocha.text
