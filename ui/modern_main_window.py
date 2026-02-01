"""
Modern Main Window - Stunning Glassmorphism Dashboard
Catppuccin Mocha theme with smooth animations
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QScrollArea, QGridLayout, QMessageBox,
    QApplication, QGraphicsDropShadowEffect, QSizePolicy, QSpacerItem,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QComboBox,
    QDialog, QFormLayout, QDialogButtonBox, QSpinBox, QDateEdit, QTimeEdit,
    QTextEdit, QCheckBox
)
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize,
    pyqtProperty, QParallelAnimationGroup, QSequentialAnimationGroup,
    QDate, QTime
)
from PyQt6.QtGui import (
    QIcon, QPixmap, QPalette, QColor, QLinearGradient, QPainter,
    QFont, QBrush, QPen
)
from ui.themes import CatppuccinMocha, AppTheme, hex_to_rgba
from ui.websocket_client import WebSocketClient
from database.db import DBManager
from services.finance import FinanceService
import config
import os


class AnimatedWidget(QWidget):
    """Base widget with animation support"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._opacity = 1.0

    def get_opacity(self):
        return self._opacity

    def set_opacity(self, value):
        self._opacity = value
        self.setWindowOpacity(value)

    opacity = pyqtProperty(float, get_opacity, set_opacity)

    def fade_in(self, duration=300):
        """Fade in animation"""
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(duration)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()


class GlassCard(QFrame):
    """Beautiful glass card with hover effects"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("glassCard")
        self._setup_style()
        self._setup_shadow()

    def _setup_style(self):
        c = CatppuccinMocha
        self.setStyleSheet(f"""
            QFrame#glassCard {{
                background: rgba(49, 50, 68, 0.4);
                border: 1px solid rgba(205, 214, 244, 0.1);
                border-radius: 20px;
            }}
            QFrame#glassCard:hover {{
                background: rgba(49, 50, 68, 0.6);
                border: 1px solid rgba(203, 166, 247, 0.3);
            }}
        """)

    def _setup_shadow(self):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)


class StatCard(GlassCard):
    """Animated statistics card"""

    def __init__(self, icon: str, title: str, value: str, color: str, parent=None):
        super().__init__(parent)
        self.color = color
        self._setup_ui(icon, title, value)

    def _setup_ui(self, icon: str, title: str, value: str):
        c = CatppuccinMocha
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        # Top row with icon
        top_row = QHBoxLayout()

        # Icon container with gradient background
        icon_container = QFrame()
        icon_container.setFixedSize(56, 56)
        icon_container.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 {self.color}, stop:1 {c.surface1});
            border-radius: 14px;
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("font-size: 24px; background: transparent;")
        icon_layout.addWidget(icon_label)

        top_row.addWidget(icon_container)
        top_row.addStretch()
        layout.addLayout(top_row)

        # Value
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"""
            font-size: 36px;
            font-weight: bold;
            color: {c.text};
        """)
        layout.addWidget(self.value_label)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            font-size: 14px;
            color: {c.subtext0};
            font-weight: 500;
        """)
        layout.addWidget(title_label)

        # Accent line
        accent_line = QFrame()
        accent_line.setFixedHeight(4)
        accent_line.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {self.color}, stop:1 transparent);
            border-radius: 2px;
        """)
        layout.addWidget(accent_line)

    def update_value(self, new_value: str):
        self.value_label.setText(new_value)

    def animate_update(self, new_value: str):
        """Animate value change"""
        # Simple pulse animation
        self.value_label.setText(new_value)


class SidebarButton(QPushButton):
    """Beautiful sidebar navigation button with animations"""

    def __init__(self, icon: str, text: str, parent=None):
        super().__init__(f"  {icon}   {text}", parent)
        self.setObjectName("sidebarBtn")
        self.setCheckable(True)
        self.setMinimumHeight(52)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._setup_style()

    def _setup_style(self):
        c = CatppuccinMocha
        self.setStyleSheet(f"""
            QPushButton#sidebarBtn {{
                background: transparent;
                color: {c.subtext0};
                border: none;
                border-radius: 12px;
                padding: 14px 20px;
                text-align: left;
                font-size: 15px;
                font-weight: 500;
            }}
            QPushButton#sidebarBtn:hover {{
                background: rgba(203, 166, 247, 0.1);
                color: {c.text};
            }}
            QPushButton#sidebarBtn:checked {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(203, 166, 247, 0.2), stop:1 transparent);
                color: {c.mauve};
                border-left: 4px solid {c.mauve};
                border-radius: 0 12px 12px 0;
                font-weight: bold;
            }}
        """)


class ModernMainWindow(QMainWindow):
    """Modern admin dashboard with Catppuccin theme and glassmorphism"""

    def __init__(self, bot_queue=None, public_url=None):
        super().__init__()
        self.bot_queue = bot_queue
        self.public_url = public_url
        c = CatppuccinMocha

        self.setWindowTitle(f"{config.APP_NAME} - Dashboard")
        self.resize(1500, 950)
        self.setMinimumSize(1200, 800)

        # Set window background
        self.setStyleSheet(f"""
            QMainWindow {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {c.crust}, stop:0.5 {c.base}, stop:1 {c.mantle});
            }}
        """)

        if os.path.exists(config.LOGO_PATH):
            self.setWindowIcon(QIcon(str(config.LOGO_PATH)))

        self.setup_ui()
        self.setup_websocket()
        self.load_dashboard_stats()

        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.load_dashboard_stats)
        self.refresh_timer.start(30000)

    def setup_ui(self):
        """Setup the main UI"""
        c = CatppuccinMocha

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.setup_sidebar(main_layout)

        # Content area
        self.setup_content_area(main_layout)

    def setup_sidebar(self, parent_layout):
        """Setup the sidebar navigation"""
        c = CatppuccinMocha

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet(f"""
            QFrame#sidebar {{
                background: {c.mantle};
                border-right: 1px solid rgba(205, 214, 244, 0.05);
            }}
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 24, 16, 24)
        sidebar_layout.setSpacing(8)

        # Logo and title
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)

        if os.path.exists(config.LOGO_PATH):
            logo_label = QLabel()
            pixmap = QPixmap(str(config.LOGO_PATH)).scaled(
                64, 64,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            header_layout.addWidget(logo_label)

        title = QLabel("Kurdistan Studio")
        title.setStyleSheet(f"""
            color: {c.text};
            font-size: 20px;
            font-weight: bold;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)

        version = QLabel(f"v{config.APP_VERSION}")
        version.setStyleSheet(f"""
            color: {c.overlay0};
            font-size: 11px;
        """)
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(version)

        sidebar_layout.addLayout(header_layout)

        # Separator
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: rgba(205, 214, 244, 0.1);")
        sidebar_layout.addWidget(sep)
        sidebar_layout.addSpacing(16)

        # Navigation buttons
        self.nav_buttons = []
        sections = [
            ("", "Dashboard", 0),
            ("", "Teachers", 1),
            ("", "Classes", 2),
            ("", "Payments", 3),
            ("", "Settings", 4),
            ("", "Reports", 5),
        ]

        for icon, text, index in sections:
            btn = SidebarButton(icon, text)
            btn.clicked.connect(lambda checked, i=index: self.switch_section(i))
            self.nav_buttons.append(btn)
            sidebar_layout.addWidget(btn)

        self.nav_buttons[0].setChecked(True)

        sidebar_layout.addStretch()

        # Connection status
        self.status_label = QLabel("Offline")
        self.status_label.setStyleSheet(f"""
            color: {c.overlay0};
            font-size: 12px;
            padding: 12px;
            background: rgba(49, 50, 68, 0.5);
            border-radius: 8px;
        """)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.status_label)

        # Exit button
        exit_btn = QPushButton("Exit")
        exit_btn.setObjectName("dangerBtn")
        exit_btn.setStyleSheet(f"""
            QPushButton#dangerBtn {{
                background: rgba(243, 139, 168, 0.2);
                color: {c.red};
                border: 1px solid rgba(243, 139, 168, 0.3);
                border-radius: 10px;
                padding: 12px;
                font-weight: bold;
            }}
            QPushButton#dangerBtn:hover {{
                background: {c.red};
                color: {c.crust};
            }}
        """)
        exit_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(exit_btn)

        parent_layout.addWidget(sidebar)

    def setup_content_area(self, parent_layout):
        """Setup the main content area"""
        c = CatppuccinMocha

        content_container = QFrame()
        content_container.setStyleSheet("background: transparent;")

        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(32, 32, 32, 32)
        content_layout.setSpacing(0)

        # Stacked widget for sections
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background: transparent;")

        # Add sections
        self.content_stack.addWidget(self.create_dashboard_section())
        self.content_stack.addWidget(self.create_teachers_section())
        self.content_stack.addWidget(self.create_classes_section())
        self.content_stack.addWidget(self.create_payments_section())
        self.content_stack.addWidget(self.create_settings_section())
        self.content_stack.addWidget(self.create_reports_section())

        content_layout.addWidget(self.content_stack)
        parent_layout.addWidget(content_container)

    def create_dashboard_section(self) -> QWidget:
        """Create the dashboard with animated stat cards"""
        c = CatppuccinMocha

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)

        # Header
        header = QLabel("Dashboard")
        header.setStyleSheet(f"""
            font-size: 32px;
            font-weight: bold;
            color: {c.text};
        """)
        layout.addWidget(header)

        subtitle = QLabel("Overview of your studio performance")
        subtitle.setStyleSheet(f"color: {c.subtext0}; font-size: 14px;")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        # Stats grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(20)

        self.card_teachers = StatCard("", "Total Teachers", "0", c.mauve)
        self.card_classes = StatCard("", "Total Classes", "0", c.green)
        self.card_revenue = StatCard("", "Total Revenue", "0 IQD", c.blue)
        self.card_debt = StatCard("", "Outstanding Debt", "0 IQD", c.red)

        stats_grid.addWidget(self.card_teachers, 0, 0)
        stats_grid.addWidget(self.card_classes, 0, 1)
        stats_grid.addWidget(self.card_revenue, 1, 0)
        stats_grid.addWidget(self.card_debt, 1, 1)

        layout.addLayout(stats_grid)

        # Recent activity section
        activity_card = GlassCard()
        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(24, 24, 24, 24)
        activity_layout.setSpacing(16)

        activity_header = QLabel("Recent Activity")
        activity_header.setStyleSheet(f"""
            font-size: 18px;
            font-weight: bold;
            color: {c.text};
        """)
        activity_layout.addWidget(activity_header)

        self.activity_list = QVBoxLayout()
        self.activity_list.setSpacing(8)

        # Placeholder
        no_activity = QLabel("No recent activity")
        no_activity.setStyleSheet(f"color: {c.overlay0}; padding: 20px;")
        no_activity.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.activity_list.addWidget(no_activity)

        activity_layout.addLayout(self.activity_list)
        layout.addWidget(activity_card)

        layout.addStretch()

        return widget

    def create_teachers_section(self) -> QWidget:
        """Create teachers management section"""
        c = CatppuccinMocha

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Header row
        header_row = QHBoxLayout()

        header = QLabel("Teachers")
        header.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {c.text};")
        header_row.addWidget(header)

        header_row.addStretch()

        add_btn = QPushButton("+ Add Teacher")
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background: {c.mauve};
                color: {c.crust};
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {c.lavender};
            }}
        """)
        add_btn.clicked.connect(self.open_add_teacher_dialog)
        header_row.addWidget(add_btn)

        layout.addLayout(header_row)

        # Search
        self.teacher_search = QLineEdit()
        self.teacher_search.setPlaceholderText("Search teachers...")
        self.teacher_search.textChanged.connect(self.filter_teachers)
        layout.addWidget(self.teacher_search)

        # Table
        self.teachers_table = QTableWidget()
        self.teachers_table.setColumnCount(6)
        self.teachers_table.setHorizontalHeaderLabels([
            "Name", "Phone", "Email", "Subject", "Hourly Rate", "Actions"
        ])

        header = self.teachers_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.teachers_table)

        self.load_teachers_data()

        return widget

    def load_teachers_data(self):
        """Load teachers into table"""
        teachers = DBManager.fetch_all("SELECT * FROM teachers ORDER BY created_at DESC")
        self.teachers_table.setRowCount(len(teachers))

        c = CatppuccinMocha

        for row, teacher in enumerate(teachers):
            self.teachers_table.setItem(row, 0, QTableWidgetItem(teacher['name']))
            self.teachers_table.setItem(row, 1, QTableWidgetItem(teacher['phone']))
            self.teachers_table.setItem(row, 2, QTableWidgetItem(teacher['email'] or '-'))
            self.teachers_table.setItem(row, 3, QTableWidgetItem(teacher['subject'] or '-'))
            self.teachers_table.setItem(row, 4, QTableWidgetItem(f"{teacher['hourly_rate']:,} IQD"))

            # View button
            btn = QPushButton("View")
            btn.setStyleSheet(f"""
                background: {c.blue};
                color: {c.crust};
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: bold;
            """)
            btn.clicked.connect(lambda checked, t_id=teacher['id']: self.view_teacher_details(t_id))
            self.teachers_table.setCellWidget(row, 5, btn)

    def filter_teachers(self):
        """Filter teachers table"""
        search = self.teacher_search.text().lower()
        for row in range(self.teachers_table.rowCount()):
            show = False
            for col in [0, 1, 2]:
                item = self.teachers_table.item(row, col)
                if item and search in item.text().lower():
                    show = True
                    break
            self.teachers_table.setRowHidden(row, not show)

    def open_add_teacher_dialog(self):
        """Open dialog to add teacher"""
        c = CatppuccinMocha

        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Teacher")
        dialog.setMinimumWidth(500)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {c.base};
            }}
            QLabel {{
                color: {c.text};
                font-weight: bold;
            }}
        """)

        layout = QFormLayout(dialog)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        name_input = QLineEdit()
        name_input.setPlaceholderText("Full name")

        phone_input = QLineEdit()
        phone_input.setPlaceholderText("Phone number")

        email_input = QLineEdit()
        email_input.setPlaceholderText("Email (optional)")

        subject_input = QLineEdit()
        subject_input.setPlaceholderText("Subject (optional)")

        rate_input = QSpinBox()
        rate_input.setRange(1000, 1000000)
        rate_input.setSingleStep(1000)
        rate_input.setValue(25000)

        pin_input = QLineEdit()
        pin_input.setText("1234")
        pin_input.setPlaceholderText("PIN code")

        layout.addRow("Name:", name_input)
        layout.addRow("Phone:", phone_input)
        layout.addRow("Email:", email_input)
        layout.addRow("Subject:", subject_input)
        layout.addRow("Hourly Rate:", rate_input)
        layout.addRow("PIN:", pin_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(lambda: self.add_teacher(
            dialog, name_input.text(), phone_input.text(), email_input.text(),
            subject_input.text(), rate_input.value(), pin_input.text()
        ))
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

        dialog.exec()

    def add_teacher(self, dialog, name, phone, email, subject, rate, pin):
        """Add new teacher"""
        import bcrypt

        if not name or not phone:
            QMessageBox.warning(self, "Error", "Name and phone are required!")
            return

        pin_hash = bcrypt.hashpw(pin.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        query = """
            INSERT INTO teachers (name, phone, email, subject, hourly_rate, pin_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        """

        if DBManager.execute_query(query, (name, phone, email, subject, rate, pin_hash)):
            QMessageBox.information(self, "Success", "Teacher added successfully!")
            self.load_teachers_data()
            dialog.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to add teacher!")

    def view_teacher_details(self, teacher_id):
        """View teacher details"""
        c = CatppuccinMocha
        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (teacher_id,))

        if not teacher:
            return

        balance = FinanceService.get_teacher_balance(teacher_id)

        msg = QMessageBox(self)
        msg.setWindowTitle(f"Teacher: {teacher['name']}")
        msg.setStyleSheet(f"background: {c.base}; color: {c.text};")
        msg.setText(f"""
Name: {teacher['name']}
Phone: {teacher['phone']}
Email: {teacher['email'] or 'N/A'}
Subject: {teacher['subject'] or 'N/A'}
Hourly Rate: {teacher['hourly_rate']:,} IQD

Total Classes: {balance['total_fees']:,} IQD
Total Paid: {balance['total_paid']:,} IQD
Outstanding: {balance['debt']:,} IQD
        """)
        msg.exec()

    def create_classes_section(self) -> QWidget:
        """Create classes management section"""
        c = CatppuccinMocha

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Header row
        header_row = QHBoxLayout()

        header = QLabel("Classes")
        header.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {c.text};")
        header_row.addWidget(header)

        header_row.addStretch()

        add_btn = QPushButton("+ Add Class")
        add_btn.clicked.connect(self.open_add_class_dialog)
        header_row.addWidget(add_btn)

        layout.addLayout(header_row)

        # Date filter
        filter_row = QHBoxLayout()
        filter_label = QLabel("Filter by date:")
        filter_label.setStyleSheet(f"color: {c.text};")
        filter_row.addWidget(filter_label)

        self.class_date_filter = QDateEdit()
        self.class_date_filter.setDate(QDate.currentDate())
        self.class_date_filter.setCalendarPopup(True)
        self.class_date_filter.dateChanged.connect(self.filter_classes)
        filter_row.addWidget(self.class_date_filter)

        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Table
        self.classes_table = QTableWidget()
        self.classes_table.setColumnCount(6)
        self.classes_table.setHorizontalHeaderLabels([
            "Teacher", "Date", "Time", "Duration", "Fee", "Status"
        ])

        header = self.classes_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.classes_table)

        self.load_classes_data()

        return widget

    def load_classes_data(self, date_filter=None):
        """Load classes into table"""
        if date_filter:
            query = """
                SELECT c.*, t.name as teacher_name
                FROM classes c
                JOIN teachers t ON c.teacher_id = t.id
                WHERE c.date = ? AND c.status != 'cancelled'
                ORDER BY c.start_time
            """
            classes = DBManager.fetch_all(query, (date_filter,))
        else:
            query = """
                SELECT c.*, t.name as teacher_name
                FROM classes c
                JOIN teachers t ON c.teacher_id = t.id
                WHERE c.date >= DATE('now') AND c.status != 'cancelled'
                ORDER BY c.date ASC, c.start_time ASC
                LIMIT 100
            """
            classes = DBManager.fetch_all(query)

        self.classes_table.setRowCount(len(classes))

        for row, cls in enumerate(classes):
            self.classes_table.setItem(row, 0, QTableWidgetItem(cls['teacher_name']))
            self.classes_table.setItem(row, 1, QTableWidgetItem(cls['date']))
            self.classes_table.setItem(row, 2, QTableWidgetItem(f"{cls['start_time']} - {cls['end_time']}"))
            self.classes_table.setItem(row, 3, QTableWidgetItem(f"{cls['duration_hours']}h"))
            self.classes_table.setItem(row, 4, QTableWidgetItem(f"{cls['fee']:,} IQD"))
            self.classes_table.setItem(row, 5, QTableWidgetItem(cls['status']))

    def filter_classes(self):
        """Filter classes by date"""
        date = self.class_date_filter.date().toString("yyyy-MM-dd")
        self.load_classes_data(date)

    def open_add_class_dialog(self):
        """Open dialog to add class"""
        c = CatppuccinMocha

        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Class")
        dialog.setMinimumWidth(500)
        dialog.setStyleSheet(f"QDialog {{ background: {c.base}; }} QLabel {{ color: {c.text}; font-weight: bold; }}")

        layout = QFormLayout(dialog)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        teacher_combo = QComboBox()
        teachers = DBManager.fetch_all("SELECT id, name, subject FROM teachers ORDER BY name")
        for teacher in teachers:
            label = f"{teacher['name']} - {teacher['subject'] or 'N/A'}"
            teacher_combo.addItem(label, teacher['id'])

        date_input = QDateEdit()
        date_input.setDate(QDate.currentDate())
        date_input.setCalendarPopup(True)

        start_time = QTimeEdit()
        start_time.setTime(QTime(8, 0))

        end_time = QTimeEdit()
        end_time.setTime(QTime(10, 0))

        layout.addRow("Teacher:", teacher_combo)
        layout.addRow("Date:", date_input)
        layout.addRow("Start Time:", start_time)
        layout.addRow("End Time:", end_time)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(lambda: self.add_class(
            dialog, teacher_combo.currentData(),
            date_input.date().toString("yyyy-MM-dd"),
            start_time.time().toString("HH:mm"),
            end_time.time().toString("HH:mm")
        ))
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

        dialog.exec()

    def add_class(self, dialog, teacher_id, date, start_time, end_time):
        """Add new class"""
        from services.scheduler import SchedulerService

        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (teacher_id,))
        if not teacher:
            QMessageBox.warning(self, "Error", "Teacher not found!")
            return

        conflict = SchedulerService.check_conflict(teacher_id, date, start_time, end_time, check_global=True)
        if conflict['conflict']:
            QMessageBox.warning(self, "Conflict", conflict['message'])
            return

        rate = teacher['hourly_rate']
        duration, fee = SchedulerService.calculate_fee(start_time, end_time, rate)

        query = """INSERT INTO classes (teacher_id, date, start_time, end_time, duration_hours, fee, status, booked_by)
                   VALUES (?, ?, ?, ?, ?, ?, 'scheduled', 'admin')"""

        if DBManager.execute_query(query, (teacher_id, date, start_time, end_time, duration, fee)):
            QMessageBox.information(self, "Success", "Class added successfully!")
            self.load_classes_data()
            dialog.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to add class!")

    def create_payments_section(self) -> QWidget:
        """Create payments section"""
        c = CatppuccinMocha

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Header
        header_row = QHBoxLayout()
        header = QLabel("Payments")
        header.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {c.text};")
        header_row.addWidget(header)
        header_row.addStretch()

        add_btn = QPushButton("+ Record Payment")
        add_btn.clicked.connect(self.open_add_payment_dialog)
        header_row.addWidget(add_btn)

        layout.addLayout(header_row)

        # Stats cards
        stats_row = QHBoxLayout()
        stats_row.setSpacing(20)

        total_revenue = DBManager.fetch_one("SELECT SUM(fee) as total FROM classes WHERE status='scheduled'")['total'] or 0
        total_paid = DBManager.fetch_one("SELECT SUM(amount) as total FROM payments")['total'] or 0
        total_debt = total_revenue - total_paid

        paid_card = StatCard("", "Total Paid", f"{total_paid:,} IQD", c.green)
        revenue_card = StatCard("", "Total Revenue", f"{total_revenue:,} IQD", c.blue)
        debt_card = StatCard("", "Total Debt", f"{total_debt:,} IQD", c.red)

        stats_row.addWidget(paid_card)
        stats_row.addWidget(revenue_card)
        stats_row.addWidget(debt_card)

        layout.addLayout(stats_row)

        # Debts list
        debts_card = GlassCard()
        debts_layout = QVBoxLayout(debts_card)
        debts_layout.setContentsMargins(24, 24, 24, 24)

        debts_header = QLabel("Outstanding Debts")
        debts_header.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {c.text};")
        debts_layout.addWidget(debts_header)

        self.load_debts_list(debts_layout)

        layout.addWidget(debts_card)
        layout.addStretch()

        return widget

    def load_debts_list(self, layout):
        """Load debts list"""
        c = CatppuccinMocha
        teachers = DBManager.fetch_all("SELECT * FROM teachers")
        debts = []

        for teacher in teachers:
            balance = FinanceService.get_teacher_balance(teacher['id'])
            if balance['debt'] > 0:
                debts.append({
                    'name': teacher['name'],
                    'debt': balance['debt']
                })

        debts.sort(key=lambda x: x['debt'], reverse=True)

        if not debts:
            no_debt = QLabel("No outstanding debts!")
            no_debt.setStyleSheet(f"color: {c.green}; padding: 20px;")
            no_debt.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(no_debt)
        else:
            for debt in debts[:10]:
                row = QHBoxLayout()
                name = QLabel(debt['name'])
                name.setStyleSheet(f"color: {c.text}; font-weight: bold;")
                row.addWidget(name)
                row.addStretch()
                amount = QLabel(f"{debt['debt']:,} IQD")
                amount.setStyleSheet(f"color: {c.red}; font-weight: bold;")
                row.addWidget(amount)
                layout.addLayout(row)

    def open_add_payment_dialog(self):
        """Open payment dialog"""
        c = CatppuccinMocha

        dialog = QDialog(self)
        dialog.setWindowTitle("Record Payment")
        dialog.setMinimumWidth(500)
        dialog.setStyleSheet(f"QDialog {{ background: {c.base}; }} QLabel {{ color: {c.text}; font-weight: bold; }}")

        layout = QFormLayout(dialog)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        teacher_combo = QComboBox()
        teachers = DBManager.fetch_all("SELECT id, name FROM teachers ORDER BY name")
        for teacher in teachers:
            teacher_combo.addItem(teacher['name'], teacher['id'])

        amount_input = QSpinBox()
        amount_input.setRange(1000, 10000000)
        amount_input.setSingleStep(1000)
        amount_input.setValue(10000)

        method_combo = QComboBox()
        method_combo.addItems(["Cash", "Transfer", "Card"])

        notes_input = QTextEdit()
        notes_input.setPlaceholderText("Notes (optional)")
        notes_input.setMaximumHeight(80)

        layout.addRow("Teacher:", teacher_combo)
        layout.addRow("Amount (IQD):", amount_input)
        layout.addRow("Method:", method_combo)
        layout.addRow("Notes:", notes_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(lambda: self.add_payment(
            dialog, teacher_combo.currentData(), amount_input.value(),
            method_combo.currentText(), notes_input.toPlainText()
        ))
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

        dialog.exec()

    def add_payment(self, dialog, teacher_id, amount, method, notes):
        """Record payment"""
        query = """INSERT INTO payments (teacher_id, amount, payment_date, payment_method, notes)
                   VALUES (?, ?, DATE('now'), ?, ?)"""

        if DBManager.execute_query(query, (teacher_id, amount, method, notes)):
            QMessageBox.information(self, "Success", "Payment recorded!")
            self.switch_section(3)
            dialog.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to record payment!")

    def create_settings_section(self) -> QWidget:
        """Create settings section"""
        c = CatppuccinMocha

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header = QLabel("Settings")
        header.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {c.text};")
        layout.addWidget(header)

        # Settings card
        settings_card = GlassCard()
        settings_layout = QVBoxLayout(settings_card)
        settings_layout.setContentsMargins(24, 24, 24, 24)
        settings_layout.setSpacing(20)

        # Opening hour
        opening_row = QHBoxLayout()
        opening_label = QLabel("Opening Hour:")
        opening_label.setStyleSheet(f"color: {c.text}; font-weight: bold;")
        opening_row.addWidget(opening_label)
        self.opening_hour_input = QSpinBox()
        self.opening_hour_input.setRange(0, 23)
        self.opening_hour_input.setValue(config.OPENING_HOUR)
        opening_row.addWidget(self.opening_hour_input)
        opening_row.addStretch()
        settings_layout.addLayout(opening_row)

        # Closing hour
        closing_row = QHBoxLayout()
        closing_label = QLabel("Closing Hour:")
        closing_label.setStyleSheet(f"color: {c.text}; font-weight: bold;")
        closing_row.addWidget(closing_label)
        self.closing_hour_input = QSpinBox()
        self.closing_hour_input.setRange(0, 23)
        self.closing_hour_input.setValue(config.CLOSING_HOUR)
        closing_row.addWidget(self.closing_hour_input)
        closing_row.addStretch()
        settings_layout.addLayout(closing_row)

        # Default rate
        rate_row = QHBoxLayout()
        rate_label = QLabel("Default Hourly Rate:")
        rate_label.setStyleSheet(f"color: {c.text}; font-weight: bold;")
        rate_row.addWidget(rate_label)
        self.default_rate_input = QSpinBox()
        self.default_rate_input.setRange(1000, 1000000)
        self.default_rate_input.setSingleStep(1000)
        self.default_rate_input.setValue(config.DEFAULT_HOURLY_RATE)
        rate_row.addWidget(self.default_rate_input)
        rate_row.addStretch()
        settings_layout.addLayout(rate_row)

        # Save button
        save_btn = QPushButton("Save Settings")
        save_btn.clicked.connect(self.save_settings)
        settings_layout.addWidget(save_btn)

        layout.addWidget(settings_card)
        layout.addStretch()

        return widget

    def save_settings(self):
        """Save settings"""
        settings = {
            'OPENING_HOUR': self.opening_hour_input.value(),
            'CLOSING_HOUR': self.closing_hour_input.value(),
            'DEFAULT_HOURLY_RATE': self.default_rate_input.value()
        }

        for key, value in settings.items():
            DBManager.execute_query(
                "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                (key, str(value))
            )

        QMessageBox.information(self, "Success", "Settings saved!")

    def create_reports_section(self) -> QWidget:
        """Create reports section"""
        c = CatppuccinMocha

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header = QLabel("Reports")
        header.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {c.text};")
        layout.addWidget(header)

        # Stats
        stats_grid = QGridLayout()
        stats_grid.setSpacing(20)

        total_teachers = DBManager.fetch_one("SELECT COUNT(*) as count FROM teachers")['count']
        total_classes = DBManager.fetch_one("SELECT COUNT(*) as count FROM classes WHERE status='scheduled'")['count']
        total_revenue = DBManager.fetch_one("SELECT SUM(fee) as total FROM classes WHERE status='scheduled'")['total'] or 0
        total_paid = DBManager.fetch_one("SELECT SUM(amount) as total FROM payments")['total'] or 0

        stats_grid.addWidget(StatCard("", "Teachers", str(total_teachers), c.mauve), 0, 0)
        stats_grid.addWidget(StatCard("", "Classes", str(total_classes), c.green), 0, 1)
        stats_grid.addWidget(StatCard("", "Revenue", f"{total_revenue:,}", c.blue), 1, 0)
        stats_grid.addWidget(StatCard("", "Collected", f"{total_paid:,}", c.teal), 1, 1)

        layout.addLayout(stats_grid)

        # Top teachers
        top_card = GlassCard()
        top_layout = QVBoxLayout(top_card)
        top_layout.setContentsMargins(24, 24, 24, 24)

        top_header = QLabel("Top Teachers by Revenue")
        top_header.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {c.text};")
        top_layout.addWidget(top_header)

        top_teachers = DBManager.fetch_all("""
            SELECT t.name, COALESCE(SUM(c.fee), 0) as revenue
            FROM teachers t
            LEFT JOIN classes c ON t.id = c.teacher_id AND c.status = 'scheduled'
            GROUP BY t.id
            ORDER BY revenue DESC
            LIMIT 5
        """)

        for teacher in top_teachers:
            row = QHBoxLayout()
            name = QLabel(teacher['name'])
            name.setStyleSheet(f"color: {c.text};")
            row.addWidget(name)
            row.addStretch()
            revenue = QLabel(f"{teacher['revenue']:,} IQD")
            revenue.setStyleSheet(f"color: {c.green}; font-weight: bold;")
            row.addWidget(revenue)
            top_layout.addLayout(row)

        layout.addWidget(top_card)
        layout.addStretch()

        return widget

    def switch_section(self, index: int):
        """Switch to a section"""
        for btn in self.nav_buttons:
            btn.setChecked(False)
        self.nav_buttons[index].setChecked(True)
        self.content_stack.setCurrentIndex(index)

        if index == 0:
            self.load_dashboard_stats()

    def setup_websocket(self):
        """Setup WebSocket connection"""
        self.ws_client = WebSocketClient()
        self.ws_client.connected.connect(self.on_ws_connected)
        self.ws_client.disconnected.connect(self.on_ws_disconnected)
        self.ws_client.stats_updated.connect(self.on_stats_updated)
        self.ws_client.start()

    def on_ws_connected(self):
        c = CatppuccinMocha
        self.status_label.setText("Connected")
        self.status_label.setStyleSheet(f"""
            color: {c.green};
            font-size: 12px;
            padding: 12px;
            background: rgba(166, 227, 161, 0.1);
            border-radius: 8px;
        """)

    def on_ws_disconnected(self):
        c = CatppuccinMocha
        self.status_label.setText("Offline")
        self.status_label.setStyleSheet(f"""
            color: {c.red};
            font-size: 12px;
            padding: 12px;
            background: rgba(243, 139, 168, 0.1);
            border-radius: 8px;
        """)

    def on_stats_updated(self, data):
        self.load_dashboard_stats()

    def load_dashboard_stats(self):
        """Load dashboard statistics"""
        try:
            total_teachers = DBManager.fetch_one("SELECT COUNT(*) as count FROM teachers")['count'] or 0
            total_classes = DBManager.fetch_one("SELECT COUNT(*) as count FROM classes")['count'] or 0

            total_revenue = 0
            total_debt = 0
            teachers = DBManager.fetch_all("SELECT id FROM teachers")
            for teacher in teachers:
                balance = FinanceService.get_teacher_balance(teacher['id'])
                total_revenue += balance.get('total_fees', 0)
                total_debt += balance.get('debt', 0)

            self.card_teachers.update_value(str(total_teachers))
            self.card_classes.update_value(str(total_classes))
            self.card_revenue.update_value(f"{total_revenue:,} IQD")
            self.card_debt.update_value(f"{total_debt:,} IQD")

        except Exception as e:
            print(f"[Dashboard] Stats error: {e}")

    def closeEvent(self, event):
        """Handle window close"""
        if hasattr(self, 'ws_client'):
            self.ws_client.stop()
            self.ws_client.wait(1000)
        event.accept()
