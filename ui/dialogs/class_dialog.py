from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QComboBox, 
                             QDateEdit, QTimeEdit, QLabel, QPushButton, QMessageBox, QGroupBox)
from PyQt6.QtCore import QDate, QTime, Qt
from database.db import DBManager
from services.scheduler import SchedulerService

class ClassDialog(QDialog):
    def __init__(self, parent=None, class_id=None, prefill_date=None, prefill_time=None):
        super().__init__(parent)
        self.class_id = class_id
        self.setWindowTitle("تۆمارکردنی وانە")
        self.setFixedWidth(400)
        
        self.setup_ui()
        self.load_teachers()
        
        if prefill_date:
            self.inp_date.setDate(prefill_date)
        if prefill_time:
            self.inp_start.setTime(prefill_time)
            self.inp_end.setTime(prefill_time.addSecs(7200)) # Default 2 hours

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        
        self.combo_teacher = QComboBox()
        self.inp_date = QDateEdit()
        self.inp_date.setCalendarPopup(True)
        self.inp_date.setDate(QDate.currentDate())
        
        self.inp_start = QTimeEdit()
        self.inp_start.setDisplayFormat("HH:mm")
        self.inp_start.setTime(QTime(14, 0)) # Default 2 PM
        self.inp_start.timeChanged.connect(self.calculate_totals)
        
        self.inp_end = QTimeEdit()
        self.inp_end.setDisplayFormat("HH:mm")
        self.inp_end.setTime(QTime(16, 0))
        self.inp_end.timeChanged.connect(self.calculate_totals)
        
        form.addRow("مامۆستا:", self.combo_teacher)
        form.addRow("بەروار:", self.inp_date)
        form.addRow("کاتی دەستپێک:", self.inp_start)
        form.addRow("کاتی کۆتایی:", self.inp_end)
        
        layout.addLayout(form)
        
        # Summary Box
        self.summary_group = QGroupBox("وردەکاری")
        sum_layout = QVBoxLayout()
        self.lbl_duration = QLabel("ماوە: 0 کاتژمێر")
        self.lbl_fee = QLabel("نرخ: 0 دینار")
        self.lbl_fee.setStyleSheet("font-weight: bold; color: green; font-size: 14px;")
        
        sum_layout.addWidget(self.lbl_duration)
        sum_layout.addWidget(self.lbl_fee)
        self.summary_group.setLayout(sum_layout)
        layout.addWidget(self.summary_group)
        
        # Buttons
        btn_save = QPushButton("تۆمارکردن")
        btn_save.clicked.connect(self.save_class)
        btn_save.setObjectName("primaryButton")
        
        layout.addWidget(btn_save)

    def load_teachers(self):
        teachers = DBManager.fetch_all("SELECT id, name, hourly_rate FROM teachers ORDER BY name")
        for t in teachers:
            self.combo_teacher.addItem(t['name'], t) # Store full dict as user data

    def calculate_totals(self):
        start = self.inp_start.time().toString("HH:mm")
        end = self.inp_end.time().toString("HH:mm")
        
        teacher_data = self.combo_teacher.currentData()
        rate = teacher_data['hourly_rate'] if teacher_data else 0
        
        try:
            duration, fee = SchedulerService.calculate_fee(start, end, rate)
            self.lbl_duration.setText(f"ماوە: {duration} کاتژمێر")
            self.lbl_fee.setText(f"نرخ: {fee:,} دینار")
            return duration, fee
        except:
            self.lbl_duration.setText("ماوە: --")
            self.lbl_fee.setText("نرخ: --")
            return 0, 0

    def save_class(self):
        teacher_data = self.combo_teacher.currentData()
        if not teacher_data:
            return

        date_str = self.inp_date.date().toString("yyyy-MM-dd")
        start_str = self.inp_start.time().toString("HH:mm")
        end_str = self.inp_end.time().toString("HH:mm")
        
        # 1. Validation
        if self.inp_start.time() >= self.inp_end.time():
            QMessageBox.warning(self, "هەڵە", "کاتی کۆتایی دەبێت لەدوای کاتی دەستپێک بێت")
            return

        # 2. Conflict Check
        check = SchedulerService.check_conflict(teacher_data['id'], date_str, start_str, end_str)
        if check['conflict']:
            QMessageBox.critical(self, "هەڵەی کات", check['message'])
            return

        # 3. Calculate Final
        duration, fee = self.calculate_totals()
        
        # 4. Save
        try:
            query = """
                INSERT INTO classes (teacher_id, date, start_time, end_time, duration_hours, fee, status)
                VALUES (?, ?, ?, ?, ?, ?, 'scheduled')
            """
            DBManager.execute_query(query, (teacher_data['id'], date_str, start_str, end_str, duration, fee))
            
            QMessageBox.information(self, "سەرکەوتوو", "وانەکە بە سەرکەوتوویی تۆمارکرا")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "هەڵە", f"کێشەیەک ڕوویدا: {e}")