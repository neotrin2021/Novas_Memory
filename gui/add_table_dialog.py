"""
Add Table Dialog
Matrix-themed popup for adding a new table to an existing database
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class AddTableDialog(QDialog):
    """Dialog for adding a new table with schema copied from existing table"""
    
    # Matrix color scheme
    MATRIX_BLACK = "#000000"
    MATRIX_GREEN = "#00FF41"
    MATRIX_GREEN_DIM = "#008F11"
    MATRIX_GREEN_DARK = "#003B00"
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Table")
        self.setMinimumWidth(400)
        
        self.table_name = ""
        
        # Apply Matrix theme
        self._apply_matrix_theme()
        
        # Setup UI
        self._setup_ui()
    
    def _apply_matrix_theme(self):
        """Apply Matrix-themed stylesheet"""
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                font-family: 'Courier New';
            }}
            
            QLabel {{
                color: {self.MATRIX_GREEN};
                font-size: 11pt;
            }}
            
            QLineEdit {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                padding: 8px;
                font-size: 11pt;
            }}
            
            QLineEdit:focus {{
                border: 2px solid {self.MATRIX_GREEN};
            }}
            
            QPushButton {{
                background-color: {self.MATRIX_GREEN_DARK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
                min-width: 100px;
            }}
            
            QPushButton:hover {{
                background-color: {self.MATRIX_GREEN_DIM};
                color: {self.MATRIX_BLACK};
            }}
            
            QPushButton:pressed {{
                background-color: {self.MATRIX_GREEN};
                color: {self.MATRIX_BLACK};
            }}
        """)
    
    def _setup_ui(self):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Title
        title_label = QLabel("// ADD NEW TABLE")
        title_label.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # Info label
        info_label = QLabel("New table will copy schema from existing table.")
        info_label.setStyleSheet("font-size: 10pt; color: #008F11;")
        layout.addWidget(info_label)
        
        # Table name input
        name_label = QLabel("Table Name:")
        layout.addWidget(name_label)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter table name (e.g., my_data)")
        layout.addWidget(self.name_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("CANCEL")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        create_btn = QPushButton("CREATE")
        create_btn.clicked.connect(self._on_create)
        button_layout.addWidget(create_btn)
        
        layout.addLayout(button_layout)
    
    def _on_create(self):
        """Handle create button click"""
        table_name = self.name_input.text().strip()
        
        if not table_name:
            # TODO: Show error
            print("Error: Table name is required!")
            return
        
        self.table_name = table_name
        self.accept()
    
    def get_table_name(self) -> str:
        """Get the entered table name"""
        return self.table_name
