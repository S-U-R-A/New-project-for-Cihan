from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QTabWidget, 
                             QLabel, QHBoxLayout, QPushButton, QMessageBox, QApplication, QFrame)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QPixmap
from ui.themes import AppTheme
from ui.teacher_tab import TeacherTab
from ui.schedule_tab import ScheduleTab
from ui.finance_tab import FinanceTab
from ui.settings_dialog import SettingsDialog
from ui.telegram_tab import TelegramTab
import config
import multiprocessing
import os

class MainWindow(QMainWindow):
    def __init__(self, bot_queue: multiprocessing.Queue, public_url=None):
        super().__init__()
        self.bot_queue = bot_queue
        self.public_url = public_url
        
        self.setWindowTitle(f"{config.APP_NAME} - PRO Edition")
        self.resize(1280, 850)
        
        if os.path.exists(config.LOGO_PATH):
            self.setWindowIcon(QIcon(str(config.LOGO_PATH)))

        # Main Layout
        central = QWidget()
        self.setCentralWidget(central)
        self.layout = QVBoxLayout(central)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(20)

        # 1. Top Header (Glass Style)
        self.setup_header()

        # 2. Main Content (Tabs)
        self.tabs = QTabWidget()
        self.tabs.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.layout.addWidget(self.tabs)
        
        self.setup_tabs()
        
        # 3. Footer / Status
        self.setup_footer()
        
        # 4. Live Sync Timer (Updates UI every 5 seconds)
        self.timer = QTimer()
        self.timer.timeout.connect(self.live_update)
        self.timer.start(5000) 
        
        self.is_dark_mode = False
        self.live_update() # First run

    def setup_header(self):
        header_frame = QFrame()
        header_frame.setObjectName("header")
        header_frame.setStyleSheet("QFrame#header { background: rgba(255,255,255,0.1); border-radius: 15px; }")
        h_layout = QHBoxLayout(header_frame)
        
        # Logo
        if os.path.exists(config.LOGO_PATH):
            logo = QLabel()
            pix = QPixmap(str(config.LOGO_PATH)).scaled(60, 60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo.setPixmap(pix)
            h_layout.addWidget(logo)
        
        # Title
        titles = QVBoxLayout()
        lbl_title = QLabel("ستۆدیۆی کوردستان")
        lbl_title.setObjectName("title")
        lbl_sub = QLabel("سیستەمی بەڕێوەبردنی زیرەک")
        lbl_sub.setObjectName("subtitle")
        titles.addWidget(lbl_title)
        titles.addWidget(lbl_sub)
        h_layout.addLayout(titles)
        
        h_layout.addStretch()
        
        # Global Link Box
        if self.public_url:
            link_btn = QPushButton(f"🌐 {self.public_url}")
            link_btn.setFlat(True)
            link_btn.setStyleSheet("color: #10b981; font-weight: bold; font-size: 14px; border: 1px dashed #10b981; padding: 10px; border-radius: 10px;")
            link_btn.clicked.connect(lambda: QApplication.clipboard().setText(self.public_url))
            h_layout.addWidget(link_btn)

        # Theme Toggle
        btn_theme = QPushButton("🌙")
        btn_theme.setFixedSize(40, 40)
        btn_theme.clicked.connect(self.toggle_theme)
        h_layout.addWidget(btn_theme)
        
        self.layout.addWidget(header_frame)

    def setup_tabs(self):
        self.teacher_tab = TeacherTab()
        self.schedule_tab = ScheduleTab() # This needs to auto-refresh
        self.finance_tab = FinanceTab()
        self.telegram_tab = TelegramTab()
        self.settings_tab = SettingsDialog()
        
        self.tabs.addTab(self.schedule_tab, "📅 خشتەی وانەکان")
        self.tabs.addTab(self.teacher_tab, "👨‍🏫 مامۆستایان")
        self.tabs.addTab(self.finance_tab, "💰 حیسابات")
        self.tabs.addTab(self.telegram_tab, "🤖 بۆتی زیرەک")
        self.tabs.addTab(self.settings_tab, "⚙️ ڕێکخستن")

    def setup_footer(self):
        self.status_bar = QLabel("سیستەم ئامادەیە...")
        self.status_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_bar.setStyleSheet("color: gray; font-size: 12px;")
        self.layout.addWidget(self.status_bar)

    def toggle_theme(self):
        app = QApplication.instance()
        self.is_dark_mode = not self.is_dark_mode
        AppTheme.apply_modern_style(app, self.is_dark_mode)

    def check_bot_messages(self):
        while not self.bot_queue.empty():
            try:
                msg_type, content = self.bot_queue.get_nowait()
                if msg_type == "LOG":
                    self.status_bar.setText(f"🤖 {content}")
            except: pass

    def live_update(self):
        # This refreshes the schedule automatically!
        self.schedule_tab.refresh_schedule()
        self.check_bot_messages()
