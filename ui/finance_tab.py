from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QLabel, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from services.finance import FinanceService
from services.invoice_generator import InvoiceGenerator
from database.db import DBManager
from ui.dialogs.payment_dialog import PaymentDialog
import os

class FinanceTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # --- Summary Header ---
        self.summary_layout = QHBoxLayout()
        self.lbl_total_revenue = QLabel("کۆی داهات: 0")
        self.lbl_total_debt = QLabel("کۆی قەرز لای خەڵک: 0")
        
        for lbl in [self.lbl_total_revenue, self.lbl_total_debt]:
            lbl.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; background: #e0e0e0; border-radius: 5px;")
        
        self.summary_layout.addWidget(self.lbl_total_revenue)
        self.summary_layout.addWidget(self.lbl_total_debt)
        layout.addLayout(self.summary_layout)
        
        # --- Toolbar ---
        toolbar = QHBoxLayout()
        btn_refresh = QPushButton("🔄 نوێکردنەوە")
        btn_refresh.clicked.connect(self.refresh_data)
        toolbar.addStretch()
        toolbar.addWidget(btn_refresh)
        layout.addLayout(toolbar)
        
        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "مامۆستا", "کۆی گشتی", "دراوە", "قەرز (ماوە)", "کردارەکان"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.data_cache = []

    def refresh_data(self):
        self.data_cache = FinanceService.get_all_balances()
        self.populate_table()
        self.update_summary()

    def update_summary(self):
        total_rev = sum(d['total_paid'] for d in self.data_cache)
        total_debt = sum(d['debt'] for d in self.data_cache)
        
        self.lbl_total_revenue.setText(f"کۆی داهات: {total_rev:,} IQD")
        self.lbl_total_debt.setText(f"کۆی قەرز لای خەڵک: {total_debt:,} IQD")
        
        if total_debt > 0:
            self.lbl_total_debt.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; background: #ffcccc; color: red; border-radius: 5px;")

    def populate_table(self):
        self.table.setRowCount(0)
        for row, data in enumerate(self.data_cache):
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(str(data['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(data['name']))
            self.table.setItem(row, 2, QTableWidgetItem(f"{data['total_fees']:,}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{data['total_paid']:,}"))
            
            debt_item = QTableWidgetItem(f"{data['debt']:,}")
            if data['debt'] > 0:
                debt_item.setForeground(QColor("red"))
            self.table.setItem(row, 4, debt_item)
            
            # Actions Button Widget
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            
            btn_pay = QPushButton("وەرگرتن")
            btn_pay.setStyleSheet("background-color: #10B981; color: white;")
            btn_pay.clicked.connect(lambda checked, d=data: self.open_payment(d))
            
            btn_inv = QPushButton("Invoice")
            btn_inv.clicked.connect(lambda checked, d=data: self.generate_invoice(d))
            
            btn_layout.addWidget(btn_pay)
            btn_layout.addWidget(btn_inv)
            
            self.table.setCellWidget(row, 5, btn_widget)

    def open_payment(self, data):
        dlg = PaymentDialog(self, data['id'], data['name'], data['debt'])
        if dlg.exec():
            self.refresh_data()

    def generate_invoice(self, data):
        # 1. Get recent unpaid/all classes
        classes = DBManager.fetch_all("SELECT * FROM classes WHERE teacher_id=?", (data['id'],))
        
        path = InvoiceGenerator.generate_invoice(
            data['name'], data['id'], classes, 
            data['total_fees'], data['total_paid'], data['debt']
        )
        
        QMessageBox.information(self, "تەواو", f"پسووڵە دروستکرا:\n{path}")
        os.startfile(path) # Opens the PDF