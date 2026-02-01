from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QLabel, QDateEdit)
from PyQt6.QtCore import Qt, QDate, QTimer
from services.scheduler import SchedulerService

class ScheduleTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
        # --- LIVE SYNC TIMER (Updates every 3 seconds) ---
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_schedule)
        self.timer.start(3000) 
        
        self.refresh_schedule()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        controls = QHBoxLayout()
        btn_prev = QPushButton("◀")
        btn_prev.setFixedSize(40, 30)
        btn_prev.clicked.connect(lambda: self.change_date(-1))
        
        self.date_picker = QDateEdit()
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.dateChanged.connect(self.refresh_schedule)
        
        btn_next = QPushButton("▶")
        btn_next.setFixedSize(40, 30)
        btn_next.clicked.connect(lambda: self.change_date(1))
        
        controls.addWidget(btn_prev)
        controls.addWidget(self.date_picker)
        controls.addWidget(btn_next)
        controls.addStretch()
        
        layout.addLayout(controls)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["کات", "مامۆستا", "ماوە", "نرخ", "دۆخ"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

    def change_date(self, days):
        self.date_picker.setDate(self.date_picker.date().addDays(days))

    def refresh_schedule(self):
        # Get data from DB
        date_str = self.date_picker.date().toString("yyyy-MM-dd")
        classes = SchedulerService.get_daily_schedule(date_str)
        
        # Check if rows changed to avoid flickering
        if self.table.rowCount() == len(classes):
            # Check content match? For simplicity, just reload for now
            pass 

        self.table.setRowCount(0)
        for row, c in enumerate(classes):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(f"{c['start_time']} - {c['end_time']}"))
            self.table.setItem(row, 1, QTableWidgetItem(c['teacher_name']))
            self.table.setItem(row, 2, QTableWidgetItem(f"{c['duration_hours']}h"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{c['fee']:,}"))
            
            status = QTableWidgetItem(c['status'])
            if c['status'] == 'scheduled':
                status.setForeground(Qt.GlobalColor.darkGreen)
            self.table.setItem(row, 4, status)
