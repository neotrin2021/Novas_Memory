"""
Nova Memory System - Add Entry Dialog
Dialog for adding new database entries
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QTextEdit, QLabel, QMessageBox
)
from PyQt6.QtGui import QFont
from typing import Dict, List


class AddEntryDialog(QDialog):
    """Dialog for adding a new entry"""
    
    # Matrix colors
    MATRIX_BLACK = "#000000"
    MATRIX_GREEN = "#00FF41"
    MATRIX_GREEN_DIM = "#008F11"
    MATRIX_GREEN_DARK = "#003B00"
    
    def __init__(self, columns: List[str], parent=None):
        super().__init__(parent)
        self.columns = columns
        self.field_widgets = {}
        
        self.setWindowTitle("Add New Entry")
        self.setMinimumWidth(600)
        
        self._apply_matrix_theme()
        self._setup_ui()
    
    def _apply_matrix_theme(self):
        """Apply Matrix theme"""
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
            }}
            
            QLabel {{
                color: {self.MATRIX_GREEN};
                font-size: 11pt;
                font-weight: bold;
            }}
            
            QLineEdit, QTextEdit {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                padding: 5px;
                font-size: 10pt;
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
        """)
    
    def _setup_ui(self):
        """Setup dialog UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("Add New Entry")
        title_label.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        info_label = QLabel("(id and timestamp are auto-generated)")
        info_label.setFont(QFont("Courier New", 9))
        layout.addWidget(info_label)
        
        # Form for input fields
        form_layout = QFormLayout()
        
        for col in self.columns:
            # Skip id and timestamp (auto-generated)
            if col.lower() in ['id', 'timestamp']:
                continue
            
            # Use QTextEdit for longer text fields
            if col.lower() in ['content', 'steps_taken', 'error']:
                widget = QTextEdit()
                widget.setMaximumHeight(100)
                widget.setPlaceholderText(f"Enter {col}...")
            else:
                widget = QLineEdit()
                widget.setPlaceholderText(f"Enter {col}...")
            
            self.field_widgets[col] = widget
            form_layout.addRow(f"{col}:", widget)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QVBoxLayout()
        
        btn_commit = QPushButton("// COMMIT")
        btn_commit.clicked.connect(self.accept)
        button_layout.addWidget(btn_commit)
        
        btn_cancel = QPushButton("// CANCEL")
        btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(btn_cancel)
        
        layout.addLayout(button_layout)
    
    def get_data(self) -> Dict:
        """Get the input values"""
        data = {}
        
        for col, widget in self.field_widgets.items():
            if isinstance(widget, QTextEdit):
                value = widget.toPlainText()
            else:
                value = widget.text()
            
            # Only add non-empty values
            if value:
                data[col] = value
        
        return data
