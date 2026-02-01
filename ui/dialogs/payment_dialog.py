from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit, 
                             QComboBox, QPushButton, QMessageBox, QLabel)
from PyQt6.QtCore import Qt
from services.finance import FinanceService

class PaymentDialog(QDialog):
    def __init__(self, parent=None, teacher_id=None, teacher_name="", debt=0):
        super().__init__(parent)
        self.teacher_id = teacher_id
        self.setWindowTitle(f"وەرگرتنی پارە - {teacher_name}")
        self.setFixedWidth(400)
        
        layout = QVBoxLayout(self)
        
        # Debt Info
        self.lbl_debt = QLabel(f"کۆی قەرز: {debt:,} IQD")
        self.lbl_debt.setStyleSheet("font-size: 16px; font-weight: bold; color: red;")
        self.lbl_debt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_debt)
        
        form = QFormLayout()
        
        self.inp_amount = QLineEdit()
        self.inp_amount.setPlaceholderText("بڕی پارە بە دینار")
        
        self.combo_method = QComboBox()
        self.combo_method.addItems(["Cash (کاش)", "FastPay", "ZainCash", "Other"])
        
        self.inp_notes = QLineEdit()
        self.inp_notes.setPlaceholderText("تێبینی...")
        
        form.addRow("بڕی پارە:", self.inp_amount)
        form.addRow("رێگا:", self.combo_method)
        form.addRow("تێبینی:", self.inp_notes)
        
        layout.addLayout(form)
        
        btn_save = QPushButton("وەرگرتن")
        btn_save.clicked.connect(self.save_payment)
        btn_save.setObjectName("primaryButton")
        layout.addWidget(btn_save)

    def save_payment(self):
        try:
            amount = int(self.inp_amount.text())
            if amount <= 0:
                raise ValueError
        except:
            QMessageBox.warning(self, "هەڵە", "تکایە بڕێکی دروست بنووسە")
            return
            
        success = FinanceService.record_payment(
            self.teacher_id, 
            amount, 
            self.combo_method.currentText(),
            self.inp_notes.text()
        )
        
        if success:
            QMessageBox.information(self, "سەرکەوتوو", "پارەکە وەرگیرا")
            self.accept()
        else:
            QMessageBox.critical(self, "هەڵە", "نەتوانرا تۆمار بکرێت")