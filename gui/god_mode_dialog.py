"""
Nova Memory System - God Mode Dialog
Advanced database management interface
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database_manager import DatabaseManager
from pathlib import Path


class GodModeDialog(QDialog):
    """God Mode - Advanced database management"""
    
    # Matrix colors
    MATRIX_BLACK = "#000000"
    MATRIX_GREEN = "#00FF41"
    MATRIX_GREEN_DIM = "#008F11"
    MATRIX_GREEN_DARK = "#003B00"
    
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.selected_db = None
        self.current_data = []
        self.current_columns = []
        
        self.setWindowTitle("GOD MODE")
        self.setGeometry(100, 100, 1200, 700)
        self._apply_matrix_theme()
        self._setup_ui()
    
    def _apply_matrix_theme(self):
        """Apply Matrix theme to dialog"""
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                font-family: 'Courier New';
            }}
            
            QLabel {{
                color: {self.MATRIX_GREEN};
                font-size: 12pt;
                font-weight: bold;
            }}
            
            QPushButton {{
                background-color: {self.MATRIX_GREEN_DARK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                padding: 10px;
                font-size: 11pt;
                font-weight: bold;
            }}
            
            QPushButton:hover {{
                background-color: {self.MATRIX_GREEN_DIM};
                color: {self.MATRIX_BLACK};
            }}
            
            QPushButton:pressed {{
                background-color: {self.MATRIX_GREEN};
                color: {self.MATRIX_BLACK};
            }}
            
            QComboBox {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                padding: 5px;
                font-size: 11pt;
            }}
            
            QTableWidget {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                gridline-color: {self.MATRIX_GREEN_DARK};
            }}
            
            QTableWidget::item {{
                padding: 5px;
            }}
            
            QTableWidget::item:selected {{
                background-color: {self.MATRIX_GREEN_DIM};
                color: {self.MATRIX_BLACK};
            }}
            
            QHeaderView::section {{
                background-color: {self.MATRIX_GREEN_DARK};
                color: {self.MATRIX_GREEN};
                border: 1px solid {self.MATRIX_GREEN_DIM};
                padding: 5px;
                font-weight: bold;
            }}
        """)
    
    def _setup_ui(self):
        """Setup the UI layout"""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        
        # Title
        title_label = QLabel("// GOD MODE - DATABASE MANAGER")
        title_label.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # STEP 1: Select Target Database
        db_layout = QHBoxLayout()
        db_label = QLabel("Target Database:")
        self.db_name_label = QLabel("[None Selected]")
        self.db_name_label.setStyleSheet(f"color: {self.MATRIX_GREEN_DIM};")
        self.btn_select_db = QPushButton("SELECT TARGET DATABASE")
        self.btn_select_db.clicked.connect(self._select_target_database)
        
        db_layout.addWidget(db_label)
        db_layout.addWidget(self.db_name_label)
        db_layout.addStretch()
        db_layout.addWidget(self.btn_select_db)
        main_layout.addLayout(db_layout)
        
        # STEP 2: Select Table + Fetch
        table_layout = QHBoxLayout()
        table_label = QLabel("Select Table:")
        self.table_combo = QComboBox()
        self.table_combo.addItem("memories")  # Default
        self.btn_fetch = QPushButton("FETCH")
        self.btn_fetch.clicked.connect(self._fetch_data)
        self.btn_fetch.setEnabled(False)  # Disabled until DB selected
        
        table_layout.addWidget(table_label)
        table_layout.addWidget(self.table_combo)
        table_layout.addWidget(self.btn_fetch)
        table_layout.addStretch()
        main_layout.addLayout(table_layout)
        
        # Data Table
        self.data_table = QTableWidget()
        self.data_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.data_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        main_layout.addWidget(self.data_table)
        
        # Close button
        close_btn = QPushButton("CLOSE")
        close_btn.clicked.connect(self.close)
        main_layout.addWidget(close_btn)
    
    def set_database_list(self, databases: list):
        """Store available databases for selection"""
        self.available_databases = databases
    
    def _select_target_database(self):
        """Handle select target database button"""
        from PyQt6.QtWidgets import QInputDialog
        
        if not hasattr(self, 'available_databases') or not self.available_databases:
            QMessageBox.warning(self, 'No Databases', 'No databases available!')
            return
        
        # Show selection dialog
        db_name, ok = QInputDialog.getItem(
            self,
            'Select Target Database',
            'Choose a database:',
            self.available_databases,
            0,
            False
        )
        
        if ok and db_name:
            self.selected_db = db_name
            self.db_name_label.setText(db_name)
            self.db_name_label.setStyleSheet(f"color: {self.MATRIX_GREEN}; font-weight: bold;")
            
            # Load tables for this database
            tables = self.db_manager.get_tables(db_name)
            self.table_combo.clear()
            if tables:
                self.table_combo.addItems(tables)
                # Set "memories" as default if it exists
                if "memories" in tables:
                    self.table_combo.setCurrentText("memories")
            
            # Enable fetch button
            self.btn_fetch.setEnabled(True)
            
            print(f"✅ God Mode: Selected database {db_name}")
    
    def _fetch_data(self):
        """Fetch and display data from selected table"""
        if not self.selected_db:
            QMessageBox.warning(self, 'No Database', 'Please select a target database first!')
            return
        
        table_name = self.table_combo.currentText()
        if not table_name:
            QMessageBox.warning(self, 'No Table', 'Please select a table!')
            return
        
        # Fetch data from database manager
        success, message, data, columns = self.db_manager.fetch_table_data(self.selected_db, table_name)
        
        if not success:
            QMessageBox.critical(self, 'Fetch Failed', message)
            return
        
        # Store data
        self.current_data = data
        self.current_columns = columns
        
        # Display in table
        self._populate_table(data, columns)
        
        print(f"✅ God Mode: Fetched {len(data)} records from {self.selected_db}.{table_name}")
    
    def _populate_table(self, data: list, columns: list):
        """Populate QTableWidget with data"""
        # Set table dimensions
        self.data_table.setRowCount(len(data))
        self.data_table.setColumnCount(len(columns))
        self.data_table.setHorizontalHeaderLabels(columns)
        
        # Populate data
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(columns):
                value = row_data.get(col_name, '')
                item = QTableWidgetItem(str(value))
                self.data_table.setItem(row_idx, col_idx, item)
        
        # Auto-resize columns to content
        self.data_table.resizeColumnsToContents()
        
        # Stretch last column to fill space
        header = self.data_table.horizontalHeader()
        header.setStretchLastSection(True)
