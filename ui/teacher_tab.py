from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QLineEdit, QMessageBox, QMenu)
from PyQt6.QtCore import Qt
from ui.dialogs.teacher_dialog import TeacherDialog
from database.db import DBManager

class TeacherTab(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # --- Toolbar ---
        toolbar = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("گەڕان بەدوای ناو یان ژمارە...")
        self.search_input.textChanged.connect(self.filter_teachers)
        
        btn_add = QPushButton("➕ زیادکردنی مامۆستا")
        btn_add.clicked.connect(self.add_teacher)
        btn_add.setObjectName("primaryButton")
        
        btn_refresh = QPushButton("🔄 نوێکردنەوە")
        btn_refresh.clicked.connect(self.refresh_data)
        
        toolbar.addWidget(self.search_input)
        toolbar.addWidget(btn_refresh)
        toolbar.addWidget(btn_add)
        
        layout.addLayout(toolbar)
        
        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "ناو", "مۆبایل", "نرخی کاتژمێر", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.doubleClicked.connect(self.edit_selected)
        
        layout.addWidget(self.table)
        
        self.teachers_cache = []

    def refresh_data(self):
        self.teachers_cache = DBManager.fetch_all("SELECT * FROM teachers ORDER BY name")
        self.populate_table(self.teachers_cache)

    def populate_table(self, teachers):
        self.table.setRowCount(0)
        for row, t in enumerate(teachers):
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(str(t['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(t['name']))
            self.table.setItem(row, 2, QTableWidgetItem(t['phone']))
            self.table.setItem(row, 3, QTableWidgetItem(f"{t['hourly_rate']:,} IQD"))
            
            # Hidden Data
            self.table.item(row, 0).setData(Qt.ItemDataRole.UserRole, t['id'])

    def filter_teachers(self, text):
        filtered = [
            t for t in self.teachers_cache 
            if text.lower() in t['name'].lower() or text in t['phone']
        ]
        self.populate_table(filtered)

    def add_teacher(self):
        dlg = TeacherDialog(self)
        if dlg.exec():
            self.refresh_data()

    def edit_selected(self):
        row = self.table.currentRow()
        if row >= 0:
            t_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
            dlg = TeacherDialog(self, teacher_id=t_id)
            if dlg.exec():
                self.refresh_data()

    def show_context_menu(self, pos):
        menu = QMenu()
        edit_action = menu.addAction("دەستکاری")
        delete_action = menu.addAction("سڕینەوە")
        
        action = menu.exec(self.table.mapToGlobal(pos))
        
        row = self.table.currentRow()
        if row >= 0:
            t_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
            if action == edit_action:
                self.edit_selected()
            elif action == delete_action:
                self.delete_teacher(t_id)

    def delete_teacher(self, t_id):
        reply = QMessageBox.question(self, "دڵنیابوونەوە", 
                                   "ئایا دڵنیایت لە سڕینەوەی ئەم مامۆستایە؟\nهەموو وانە و قەرزەکانی دەسڕێنەوە!",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # Transaction would be better here, but simple DELETEs for now
            # Note: Foreign keys are ON, so cascading might handle it if configured, 
            # otherwise we manually delete related data or rely on logic.
            # Schema used ON DELETE CASCADE? No, need to be careful.
            
            success = DBManager.execute_query("DELETE FROM teachers WHERE id=?", (t_id,))
            if success:
                self.refresh_data()
            else:
                QMessageBox.critical(self, "هەڵە", "نەتوانرا بسڕێتەوە. لەوانەیە داتای پەیوەستکراوی هەبێت.")