"""
Nova Memory System - Edit Entry Dialog
Dialog for editing existing database entries
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QTextEdit, QLabel, QMessageBox
)
from PyQt6.QtGui import QFont
from typing import Dict, List


class EditEntryDialog(QDialog):
    """Dialog for editing an existing entry"""
    
    # Matrix colors
    MATRIX_BLACK = "#000000"
    MATRIX_GREEN = "#00FF41"
    MATRIX_GREEN_DIM = "#008F11"
    MATRIX_GREEN_DARK = "#003B00"
    
    def __init__(self, entry_data: Dict, columns: List[str], parent=None):
        super().__init__(parent)
        self.entry_data = entry_data
        self.columns = columns
        self.field_widgets = {}
        
        self.setWindowTitle("Edit Entry")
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
        title_label = QLabel(f"Edit Entry ID: {self.entry_data.get('id', self.entry_data.get('ID'))}")
        title_label.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # Form for editable fields
        form_layout = QFormLayout()
        
        for col in self.columns:
            # Skip id and timestamp (non-editable)
            if col.lower() in ['id', 'timestamp']:
                continue
            
            value = self.entry_data.get(col, '')
            
            # Use QTextEdit for longer text fields
            if col.lower() in ['content', 'steps_taken', 'error']:
                widget = QTextEdit()
                widget.setPlainText(str(value) if value else '')
                widget.setMaximumHeight(100)
            else:
                widget = QLineEdit()
                widget.setText(str(value) if value else '')
            
            self.field_widgets[col] = widget
            form_layout.addRow(f"{col}:", widget)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QVBoxLayout()
        
        btn_commit = QPushButton("// COMMIT CHANGES")
        btn_commit.clicked.connect(self.accept)
        button_layout.addWidget(btn_commit)
        
        btn_cancel = QPushButton("// CANCEL")
        btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(btn_cancel)
        
        layout.addLayout(button_layout)
    
    def get_updates(self) -> Dict:
        """Get the updated values"""
        updates = {}
        
        for col, widget in self.field_widgets.items():
            if isinstance(widget, QTextEdit):
                value = widget.toPlainText()
            else:
                value = widget.text()
            
            updates[col] = value
        
        return updates
