import os
import requests
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
                             QListWidgetItem, QLabel, QLineEdit, QPushButton, 
                             QScrollArea, QFrame, QFileDialog, QMessageBox, QSplitter)
from PyQt6.QtGui import QPixmap, QIcon, QColor
from PyQt6.QtCore import Qt, QSize, QTimer
from database.db import DBManager
import config

class TelegramTab(QWidget):
    def __init__(self):
        super().__init__()
        self.current_chat_id = None
        self.setup_ui()
        
        # Timer to refresh messages live
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_chat)
        self.timer.start(2000) # Every 2 seconds

        self.refresh_users()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # --- LEFT: User List ---
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        self.search_inp = QLineEdit()
        self.search_inp.setPlaceholderText("گەڕان...")
        self.search_inp.textChanged.connect(self.filter_users)
        
        self.user_list = QListWidget()
        self.user_list.itemClicked.connect(self.user_selected)
        self.user_list.setStyleSheet("QListWidget::item { padding: 10px; border-bottom: 1px solid #ddd; }")
        
        left_layout.addWidget(self.search_inp)
        left_layout.addWidget(self.user_list)
        
        # --- RIGHT: Chat Area ---
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Header
        self.chat_header = QLabel("دیاریکردنی بەکارهێنەر")
        self.chat_header.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px; background: #f0f0f0;")
        right_layout.addWidget(self.chat_header)
        
        # Messages Scroll Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.msg_container = QWidget()
        self.msg_layout = QVBoxLayout(self.msg_container)
        self.msg_layout.addStretch()
        self.scroll.setWidget(self.msg_container)
        right_layout.addWidget(self.scroll)
        
        # Input Area
        input_area = QHBoxLayout()
        
        btn_attach = QPushButton("📷")
        btn_attach.setFixedSize(40, 40)
        btn_attach.clicked.connect(self.send_image)
        
        btn_voice = QPushButton("🎤")
        btn_voice.setFixedSize(40, 40)
        btn_voice.clicked.connect(self.send_voice_file) # Sending file logic
        
        self.msg_input = QLineEdit()
        self.msg_input.setPlaceholderText("نامەکەت بنووسە...")
        self.msg_input.returnPressed.connect(self.send_text)
        
        btn_send = QPushButton("ناردن")
        btn_send.clicked.connect(self.send_text)
        btn_send.setStyleSheet("background-color: #2563EB; color: white; font-weight: bold;")
        
        input_area.addWidget(btn_attach)
        input_area.addWidget(btn_voice)
        input_area.addWidget(self.msg_input)
        input_area.addWidget(btn_send)
        
        right_layout.addLayout(input_area)
        
        # Add to Splitter
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([300, 800])
        layout.addWidget(splitter)

    def refresh_users(self):
        """Loads users from DB (Teachers who have chat_id or raw users)"""
        # Get Teachers linked to Telegram
        teachers = DBManager.fetch_all("SELECT name, photo_path, telegram_chat_id FROM teachers WHERE telegram_chat_id IS NOT NULL")
        
        # Also get raw chat IDs from messages if not in teachers (Optional advanced logic)
        # For now, we list connected teachers
        
        self.user_list.clear()
        for t in teachers:
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, t['telegram_chat_id'])
            item.setText(f"{t['name']}")
            
            # Avatar
            if t['photo_path'] and os.path.exists(t['photo_path']):
                icon = QIcon(t['photo_path'])
                item.setIcon(icon)
            else:
                item.setIcon(QIcon("assets/images/default_user.png")) # Placeholder
            
            self.user_list.addItem(item)

    def filter_users(self, text):
        # Simple filter
        for i in range(self.user_list.count()):
            item = self.user_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())

    def user_selected(self, item):
        self.current_chat_id = item.data(Qt.ItemDataRole.UserRole)
        self.chat_header.setText(f"چات لەگەڵ: {item.text()}")
        self.refresh_chat()

    def refresh_chat(self):
        if not self.current_chat_id: return
        
        messages = DBManager.fetch_all("""
            SELECT * FROM chat_messages 
            WHERE chat_id = ? 
            ORDER BY created_at ASC
        """, (self.current_chat_id,))
        
        # Clear layout (inefficient for large chats, but ok for now)
        for i in reversed(range(self.msg_layout.count())): 
            w = self.msg_layout.itemAt(i).widget()
            if w: w.setParent(None)

        self.msg_layout.addStretch() # Push messages to bottom
        
        for msg in messages:
            self.add_message_bubble(msg)
            
        # Scroll to bottom
        self.scroll.verticalScrollBar().setValue(self.scroll.verticalScrollBar().maximum())

    def add_message_bubble(self, msg):
        bubble = QLabel()
        is_admin = msg['sender_type'] == 'admin'
        
        # Content
        if msg['message_type'] == 'text':
            bubble.setText(msg['content'])
        elif msg['message_type'] == 'image':
            bubble.setText("📷 [وێنە نێردرا]")
            # Logic to show image thumbnail could go here
        elif msg['message_type'] == 'voice':
            bubble.setText("🎤 [نامەی دەنگی]")
        
        # Styling
        style = """
            padding: 10px; 
            border-radius: 10px; 
            max-width: 300px;
        """
        if is_admin:
            style += "background-color: #DCF8C6; margin-left: auto;" # Green, Right
            bubble.setAlignment(Qt.AlignmentFlag.AlignRight)
        else:
            style += "background-color: #FFFFFF; border: 1px solid #ddd;" # White, Left
            bubble.setAlignment(Qt.AlignmentFlag.AlignLeft)
            
        bubble.setStyleSheet(style)
        self.msg_layout.addWidget(bubble)

    # --- SENDING ACTIONS ---

    def send_to_api(self, method, params=None, files=None):
        """Helper to call Telegram API directly"""
        # Get Token from DB (Dynamic)
        row = DBManager.fetch_one("SELECT value FROM settings WHERE key='bot_token'")
        token = row['value'] if row else config.BOT_TOKEN
        
        if not token:
            QMessageBox.warning(self, "هەڵە", "تکایە سەرەتا Token دابنێ لە ڕێکخستنەکان")
            return False

        url = f"https://api.telegram.org/bot{token}/{method}"
        try:
            resp = requests.post(url, data=params, files=files)
            return resp.json().get("ok", False)
        except Exception as e:
            print(e)
            return False

    def send_text(self):
        text = self.msg_input.text()
        if not text or not self.current_chat_id: return
        
        # 1. Send via API
        if self.send_to_api("sendMessage", {"chat_id": self.current_chat_id, "text": text}):
            # 2. Save to DB
            query = "INSERT INTO chat_messages (chat_id, sender_type, message_type, content) VALUES (?, 'admin', 'text', ?)"
            DBManager.execute_query(query, (self.current_chat_id, text))
            self.msg_input.clear()
            self.refresh_chat()

    def send_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "هەڵبژاردنی وێنە", "", "Images (*.png *.jpg)")
        if path and self.current_chat_id:
            with open(path, 'rb') as f:
                if self.send_to_api("sendPhoto", {"chat_id": self.current_chat_id}, {"photo": f}):
                    # Save to DB
                    query = "INSERT INTO chat_messages (chat_id, sender_type, message_type, content) VALUES (?, 'admin', 'image', ?)"
                    DBManager.execute_query(query, (self.current_chat_id, path))
                    self.refresh_chat()

    def send_voice_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "هەڵبژاردنی دەنگ", "", "Audio (*.mp3 *.ogg *.wav)")
        if path and self.current_chat_id:
            with open(path, 'rb') as f:
                if self.send_to_api("sendVoice", {"chat_id": self.current_chat_id}, {"voice": f}):
                    # Save to DB
                    query = "INSERT INTO chat_messages (chat_id, sender_type, message_type, content) VALUES (?, 'admin', 'voice', ?)"
                    DBManager.execute_query(query, (self.current_chat_id, path))
                    self.refresh_chat()