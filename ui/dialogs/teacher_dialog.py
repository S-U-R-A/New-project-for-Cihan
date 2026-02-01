import os
import shutil
import bcrypt
import random
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFileDialog, QMessageBox, QFormLayout)
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt
from config import ASSETS_DIR
from database.db import DBManager
from utils.validators import Validators

class TeacherDialog(QDialog):
    def __init__(self, parent=None, teacher_id=None):
        super().__init__(parent)
        self.teacher_id = teacher_id
        self.photo_path = None
        
        self.setWindowTitle("زیادکردنی مامۆستا" if not teacher_id else "دەستکاری مامۆستا")
        self.setFixedWidth(500)
        self.setup_ui()
        
        if teacher_id:
            self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # --- Photo Section ---
        photo_layout = QHBoxLayout()
        self.lbl_photo = QLabel("وێنە")
        self.lbl_photo.setFixedSize(100, 100)
        self.lbl_photo.setStyleSheet("border: 2px dashed #ccc; border-radius: 50px;")
        self.lbl_photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        btn_upload = QPushButton("هەڵبژاردنی وێنە")
        btn_upload.clicked.connect(self.select_photo)
        
        photo_layout.addWidget(self.lbl_photo)
        photo_layout.addWidget(btn_upload)
        photo_layout.addStretch()
        layout.addLayout(photo_layout)
        
        # --- Form Section ---
        form = QFormLayout()
        
        self.inp_name = QLineEdit()
        self.inp_phone = QLineEdit()
        self.inp_email = QLineEdit()
        self.inp_rate = QLineEdit("25000")
        
        form.addRow("ناوی سیانی:", self.inp_name)
        form.addRow("ژمارەی مۆبایل:", self.inp_phone)
        form.addRow("ئیمەیڵ:", self.inp_email)
        form.addRow("نرخی کاتژمێر (دینار):", self.inp_rate)
        
        layout.addLayout(form)
        
        # --- Security Section (PIN) ---
        pin_layout = QHBoxLayout()
        self.inp_pin = QLineEdit()
        self.inp_pin.setPlaceholderText("PIN کۆدی ٦ ژمارە")
        btn_gen_pin = QPushButton("دروستکردن")
        btn_gen_pin.clicked.connect(self.generate_pin)
        
        pin_layout.addWidget(QLabel("PIN کۆد:"))
        pin_layout.addWidget(self.inp_pin)
        pin_layout.addWidget(btn_gen_pin)
        layout.addLayout(pin_layout)
        
        # --- Buttons ---
        btn_box = QHBoxLayout()
        btn_save = QPushButton("تۆمارکردن")
        btn_save.clicked.connect(self.save_teacher)
        btn_cancel = QPushButton("پەشیمانبوونەوە")
        btn_cancel.clicked.connect(self.reject)
        
        btn_save.setObjectName("primaryButton") # For theming
        
        btn_box.addStretch()
        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_save)
        layout.addLayout(btn_box)

    def generate_pin(self):
        pin = str(random.randint(100000, 999999))
        self.inp_pin.setText(pin)

    def select_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "هەڵبژاردنی وێنە", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self.photo_path = path
            pixmap = QPixmap(path).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            self.lbl_photo.setPixmap(pixmap)

    def load_data(self):
        data = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (self.teacher_id,))
        if data:
            self.inp_name.setText(data['name'])
            self.inp_phone.setText(data['phone'])
            self.inp_email.setText(data['email'] or "")
            self.inp_rate.setText(str(data['hourly_rate']))
            self.inp_pin.setPlaceholderText("تەنها ئەگەر دەتەوێت بیگۆڕیت")
            
            if data['photo_path'] and os.path.exists(data['photo_path']):
                self.photo_path = data['photo_path']
                self.lbl_photo.setPixmap(QPixmap(data['photo_path']).scaled(100, 100))

    def save_teacher(self):
        name = self.inp_name.text()
        phone = self.inp_phone.text()
        rate = self.inp_rate.text()
        pin = self.inp_pin.text()
        
        # Validation
        if not Validators.validate_name(name):
            QMessageBox.warning(self, "هەڵە", "تکایە ناوێکی تەواو بنووسە")
            return
        if not Validators.validate_phone(phone):
            QMessageBox.warning(self, "هەڵە", "ژمارەی مۆبایل هەڵەیە. نموونە: 07501234567")
            return
            
        clean_phone = Validators.sanitize_phone(phone)
        
        # PIN Handling
        pin_hash = None
        if pin:
            if not Validators.validate_pin(pin):
                QMessageBox.warning(self, "هەڵە", "PIN دەبێت ٦ ژمارە بێت")
                return
            # Hash PIN
            salt = bcrypt.gensalt()
            pin_hash = bcrypt.hashpw(pin.encode('utf-8'), salt).decode('utf-8')
        elif not self.teacher_id:
            QMessageBox.warning(self, "هەڵە", "تکایە PIN کۆد دابنێ")
            return

        # Photo Handling
        final_photo_path = None
        if self.photo_path:
            # Check if it's already in our assets
            if str(ASSETS_DIR) in self.photo_path:
                final_photo_path = self.photo_path
            else:
                ext = os.path.splitext(self.photo_path)[1]
                filename = f"teacher_{clean_phone}{ext}"
                target = os.path.join(ASSETS_DIR, "teacher_photos", filename)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                shutil.copy(self.photo_path, target)
                final_photo_path = target

        # Database Op
        try:
            if self.teacher_id:
                query = "UPDATE teachers SET name=?, phone=?, email=?, hourly_rate=?, updated_at=CURRENT_TIMESTAMP"
                params = [name, clean_phone, self.inp_email.text(), int(rate)]
                
                if pin_hash:
                    query += ", pin_hash=?"
                    params.append(pin_hash)
                if final_photo_path:
                    query += ", photo_path=?"
                    params.append(final_photo_path)
                    
                query += " WHERE id=?"
                params.append(self.teacher_id)
                DBManager.execute_query(query, tuple(params))
            else:
                query = """INSERT INTO teachers (name, phone, email, hourly_rate, pin_hash, photo_path) 
                           VALUES (?, ?, ?, ?, ?, ?)"""
                DBManager.execute_query(query, (name, clean_phone, self.inp_email.text(), int(rate), pin_hash, final_photo_path))
            
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "هەڵە", f"کێشەیەک ڕوویدا: {str(e)}")