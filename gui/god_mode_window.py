"""
Nova Memory System - God Mode Window
Complete database editing interface
"""
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QComboBox, QTableWidget,
    QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database_manager import DatabaseManager


class GodModeWindow(QMainWindow):
    """God Mode window for complete database control"""
    
    # Matrix color scheme
    MATRIX_BLACK = "#000000"
    MATRIX_GREEN = "#00FF41"
    MATRIX_GREEN_DIM = "#008F11"
    MATRIX_GREEN_DARK = "#003B00"
    
    def __init__(self, db_path: Path, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_path = db_path
        self.db_manager = db_manager
        self.selected_database = None
        self.current_table_data = []
        self.current_columns = []
        
        self.setWindowTitle("God Mode - Database Editor")
        self.setGeometry(150, 150, 1200, 700)
        
        # Apply Matrix theme
        self._apply_matrix_theme()
        
        # Setup UI
        self._setup_ui()
    
    def _apply_matrix_theme(self):
        """Apply Matrix-themed stylesheet"""
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {self.MATRIX_BLACK};
            }}
            
            QWidget {{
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
            
            QPushButton:disabled {{
                background-color: #001a00;
                color: #004d00;
                border: 2px solid #003300;
            }}
            
            QComboBox {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                padding: 5px;
                font-size: 11pt;
            }}
            
            QComboBox:hover {{
                background-color: {self.MATRIX_GREEN_DARK};
            }}
            
            QComboBox::drop-down {{
                border: none;
                background-color: {self.MATRIX_GREEN_DARK};
                width: 20px;
            }}
            
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {self.MATRIX_GREEN};
                margin-right: 5px;
            }}
            
            QComboBox QAbstractItemView {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                selection-background-color: {self.MATRIX_GREEN_DIM};
                selection-color: {self.MATRIX_BLACK};
            }}
            
            QTableWidget {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                gridline-color: {self.MATRIX_GREEN_DARK};
                font-size: 10pt;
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
                padding: 5px;
                border: 1px solid {self.MATRIX_GREEN_DIM};
                font-weight: bold;
            }}
        """)
    
    def _setup_ui(self):
        """Setup the God Mode UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Title
        title_label = QLabel("⚡ GOD MODE - COMPLETE DATABASE CONTROL ⚡")
        title_label.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # STEP 1: Select Target Database
        db_layout = QHBoxLayout()
        db_label = QLabel("Target Database:")
        db_layout.addWidget(db_label)
        
        self.btn_select_db = QPushButton("// SELECT DATABASE")
        self.btn_select_db.clicked.connect(self._select_target_database)
        db_layout.addWidget(self.btn_select_db)
        
        self.lbl_selected_db = QLabel("")
        self.lbl_selected_db.setStyleSheet(f"color: {self.MATRIX_GREEN}; font-size: 14pt;")
        db_layout.addWidget(self.lbl_selected_db)
        
        db_layout.addStretch()
        main_layout.addLayout(db_layout)
        
        # STEP 2: Select Table + Fetch Button
        table_layout = QHBoxLayout()
        table_label = QLabel("Select Table:")
        table_layout.addWidget(table_label)
        
        self.combo_table = QComboBox()
        self.combo_table.setEnabled(False)
        table_layout.addWidget(self.combo_table)
        
        self.btn_fetch = QPushButton("// FETCH DATA")
        self.btn_fetch.setEnabled(False)
        self.btn_fetch.clicked.connect(self._fetch_table_data)
        table_layout.addWidget(self.btn_fetch)
        
        table_layout.addStretch()
        main_layout.addLayout(table_layout)
        
        # Data Table Display
        self.table_widget = QTableWidget()
        self.table_widget.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_widget.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        main_layout.addWidget(self.table_widget)
        
        # Action Buttons Row
        button_layout = QHBoxLayout()
        
        self.btn_edit = QPushButton("// EDIT ENTRY")
        self.btn_edit.setEnabled(False)
        self.btn_edit.clicked.connect(self._edit_entry)
        button_layout.addWidget(self.btn_edit)
        
        self.btn_add = QPushButton("// ADD ENTRY")
        self.btn_add.setEnabled(False)
        self.btn_add.clicked.connect(self._add_entry)
        button_layout.addWidget(self.btn_add)
        
        self.btn_delete = QPushButton("// DELETE ENTRY")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self._delete_entry)
        button_layout.addWidget(self.btn_delete)
        
        self.btn_new_month = QPushButton("// NEW MONTH")
        self.btn_new_month.setEnabled(False)
        self.btn_new_month.clicked.connect(self._new_month)
        button_layout.addWidget(self.btn_new_month)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
    
    def _select_target_database(self):
        """Select a database from the list (Step 1)"""
        # Get list of databases
        databases = self.db_manager.get_all_databases()
        
        if not databases:
            QMessageBox.warning(self, 'No Databases', 'No databases found!')
            return
        
        # Show selection dialog
        from PyQt6.QtWidgets import QInputDialog
        db_name, ok = QInputDialog.getItem(
            self,
            'Select Target Database',
            'Choose database for God Mode:',
            databases,
            0,
            False
        )
        
        if ok and db_name:
            self.selected_database = db_name
            self.lbl_selected_db.setText(f"📁 {db_name}")
            
            # Load tables
            tables = self.db_manager.get_tables(db_name)
            self.combo_table.clear()
            self.combo_table.addItems(tables)
            self.combo_table.setEnabled(True)
            self.btn_fetch.setEnabled(True)
            
            print(f"✅ God Mode: Selected database {db_name}")
    
    def _fetch_table_data(self):
        """Fetch and display table data (Step 2)"""
        if not self.selected_database:
            QMessageBox.warning(self, 'No Database', 'Please select a database first!')
            return
        
        table_name = self.combo_table.currentText()
        if not table_name:
            QMessageBox.warning(self, 'No Table', 'Please select a table!')
            return
        
        # Fetch data from database
        success, message, data, columns = self.db_manager.fetch_table_data(
            self.selected_database, table_name
        )
        
        if not success:
            QMessageBox.critical(self, 'Fetch Failed', message)
            return
        
        # Store data
        self.current_table_data = data
        self.current_columns = columns
        
        # Display in table widget
        self._display_table_data(data, columns)
        
        # Enable action buttons
        self.btn_edit.setEnabled(True)
        self.btn_add.setEnabled(True)
        self.btn_delete.setEnabled(True)
        self.btn_new_month.setEnabled(True)
        
        QMessageBox.information(self, 'Success', message)
    
    def _display_table_data(self, data, columns):
        """Display fetched data in table widget"""
        # Clear existing data
        self.table_widget.clear()
        
        # Set row and column count
        self.table_widget.setRowCount(len(data))
        self.table_widget.setColumnCount(len(columns))
        
        # Set column headers
        self.table_widget.setHorizontalHeaderLabels(columns)
        
        # Populate table
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(columns):
                value = row_data.get(col_name, '')
                item = QTableWidgetItem(str(value))
                self.table_widget.setItem(row_idx, col_idx, item)
        
        # Resize columns to content
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        
        print(f"✅ God Mode: Displayed {len(data)} rows with {len(columns)} columns")
    
    def _edit_entry(self):
        """Edit selected entry (Step 3)"""
        # Get selected row
        selected_rows = self.table_widget.selectedIndexes()
        if not selected_rows:
            QMessageBox.warning(self, 'No Selection', 'Please select an entry to edit!')
            return
        
        row_idx = selected_rows[0].row()
        entry_data = self.current_table_data[row_idx]
        entry_id = entry_data.get('id') or entry_data.get('ID')
        
        if entry_id is None:
            QMessageBox.critical(self, 'Error', 'Could not find entry ID!')
            return
        
        # Create edit dialog
        from gui.edit_entry_dialog import EditEntryDialog
        dialog = EditEntryDialog(entry_data, self.current_columns, self)
        
        if dialog.exec():
            updates = dialog.get_updates()
            
            # Update in database
            table_name = self.combo_table.currentText()
            success, message = self.db_manager.update_entry(
                self.selected_database, table_name, entry_id, updates
            )
            
            if success:
                QMessageBox.information(self, 'Success', message)
                # Refresh table
                self._fetch_table_data()
            else:
                QMessageBox.critical(self, 'Update Failed', message)
    
    def _add_entry(self):
        """Add new entry (Step 4)"""
        # Create add dialog
        from gui.add_entry_dialog import AddEntryDialog
        dialog = AddEntryDialog(self.current_columns, self)
        
        if dialog.exec():
            new_data = dialog.get_data()
            
            # Add to database
            table_name = self.combo_table.currentText()
            success, message, new_id = self.db_manager.add_entry(
                self.selected_database, table_name, new_data
            )
            
            if success:
                QMessageBox.information(self, 'Success', message)
                # Refresh table
                self._fetch_table_data()
            else:
                QMessageBox.critical(self, 'Add Failed', message)
    
    def _delete_entry(self):
        """Delete selected entry (Step 5)"""
        # Get selected row
        selected_rows = self.table_widget.selectedIndexes()
        if not selected_rows:
            QMessageBox.warning(self, 'No Selection', 'Please select an entry to delete!')
            return
        
        row_idx = selected_rows[0].row()
        entry_data = self.current_table_data[row_idx]
        entry_id = entry_data.get('id') or entry_data.get('ID')
        
        if entry_id is None:
            QMessageBox.critical(self, 'Error', 'Could not find entry ID!')
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self,
            'Confirm Deletion',
            f'Are you sure you want to delete entry ID {entry_id}?\n\nThis action cannot be undone!',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.No:
            return
        
        # Delete from database
        table_name = self.combo_table.currentText()
        success, message = self.db_manager.delete_entry(
            self.selected_database, table_name, entry_id
        )
        
        if success:
            QMessageBox.information(self, 'Success', message)
            # Refresh table
            self._fetch_table_data()
        else:
            QMessageBox.critical(self, 'Delete Failed', message)
    
    def _new_month(self):
        """Archive current database and create fresh one (Step 6)"""
        # Only works on Novas_Memory.db
        if self.selected_database != "Novas_Memory.db":
            QMessageBox.warning(
                self,
                'Wrong Database',
                'New Month feature only works on "Novas_Memory.db"!\n\nPlease select Novas_Memory.db first.'
            )
            return
        
        # Confirm action
        from datetime import datetime
        now = datetime.now()
        
        if now.month == 1:
            prev_month = "December"
            prev_year = now.year - 1
        else:
            import calendar
            prev_month = calendar.month_name[now.month - 1]
            prev_year = now.year
        
        archive_name = f"{prev_month}{prev_year}.db"
        
        reply = QMessageBox.question(
            self,
            'Confirm New Month',
            f'This will:\n\n'
            f'1. Rename "Novas_Memory.db" to "{archive_name}"\n'
            f'2. Create a fresh "Novas_Memory.db" with the same schema\n\n'
            f'Continue?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.No:
            return
        
        # Execute archive and create
        success, message = self.db_manager.archive_and_create_new_month("Novas_Memory.db")
        
        if success:
            QMessageBox.information(self, 'Success', message)
            # Clear table and reset
            self.table_widget.clear()
            self.current_table_data = []
            self.current_columns = []
            self.btn_edit.setEnabled(False)
            self.btn_add.setEnabled(False)
            self.btn_delete.setEnabled(False)
            self.btn_new_month.setEnabled(False)
        else:
            QMessageBox.critical(self, 'New Month Failed', message)
