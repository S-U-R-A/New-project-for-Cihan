from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTabWidget, QFormLayout, 
                             QLineEdit, QPushButton, QMessageBox, QLabel)
from database.db import DBManager
import config

class SettingsDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Tab 1: General
        self.tab_general = QWidget()
        gen_layout = QVBoxLayout(self.tab_general)
        form_gen = QFormLayout()
        self.inp_studio_name = QLineEdit(config.ORG_NAME)
        form_gen.addRow("ناوی ستۆدیۆ:", self.inp_studio_name)
        gen_layout.addLayout(form_gen)
        
        # Tab 2: Connections (NEW)
        self.tab_conn = QWidget()
        conn_layout = QVBoxLayout(self.tab_conn)
        form_conn = QFormLayout()
        
        self.inp_bot_token = QLineEdit()
        self.inp_bot_token.setPlaceholderText("Telegram Bot Token")
        self.inp_bot_token.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.inp_email = QLineEdit()
        self.inp_email.setPlaceholderText("example@gmail.com")
        
        self.inp_email_pass = QLineEdit()
        self.inp_email_pass.setPlaceholderText("Gmail App Password")
        self.inp_email_pass.setEchoMode(QLineEdit.EchoMode.Password)
        
        form_conn.addRow("Bot Token:", self.inp_bot_token)
        form_conn.addRow("Gmail:", self.inp_email)
        form_conn.addRow("App Password:", self.inp_email_pass)
        
        btn_save = QPushButton("تۆمارکردنی زانیارییەکان")
        btn_save.clicked.connect(self.save_connections)
        btn_save.setStyleSheet("background-color: #2563EB; color: white; font-weight: bold; padding: 10px;")
        
        conn_layout.addLayout(form_conn)
        conn_layout.addWidget(btn_save)
        conn_layout.addStretch()

        tabs.addTab(self.tab_general, "گشتی")
        tabs.addTab(self.tab_conn, "پەیوەندییەکان (Bot & Email)")

    def load_settings(self):
        # Load from DB or Config
        token = DBManager.fetch_one("SELECT value FROM settings WHERE key='bot_token'")
        if token: self.inp_bot_token.setText(token['value'])
        
        email = DBManager.fetch_one("SELECT value FROM settings WHERE key='email_address'")
        if email: self.inp_email.setText(email['value'])

    def save_connections(self):
        token = self.inp_bot_token.text()
        email = self.inp_email.text()
        pwd = self.inp_email_pass.text()
        
        # Save to DB so they persist
        DBManager.execute_query("INSERT OR REPLACE INTO settings (key, value) VALUES ('bot_token', ?)", (token,))
        DBManager.execute_query("INSERT OR REPLACE INTO settings (key, value) VALUES ('email_address', ?)", (email,))
        DBManager.execute_query("INSERT OR REPLACE INTO settings (key, value) VALUES ('email_password', ?)", (pwd,))
        
        QMessageBox.information(self, "سەرکەوتوو", "زانیارییەکان نوێکرانەوە!\nپێویستە بەرنامەکە دابخەیت و بیکەیتەوە بۆ کارکردن.")