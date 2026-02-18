"""
Error Dialog
Red-themed popup for displaying validation errors with attitude
"""
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ErrorDialog(QDialog):
    """Red-themed error dialog with snarky messages"""
    
    # Red error color scheme
    ERROR_BLACK = "#000000"
    ERROR_RED = "#FF0000"
    ERROR_RED_DIM = "#AA0000"
    ERROR_RED_DARK = "#550000"
    
    def __init__(self, message: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ERROR")
        self.setMinimumWidth(400)
        
        # Apply red theme
        self._apply_error_theme()
        
        # Setup UI
        self._setup_ui(message)
    
    def _apply_error_theme(self):
        """Apply red-themed stylesheet"""
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {self.ERROR_BLACK};
                color: {self.ERROR_RED};
                font-family: 'Courier New';
                border: 3px solid {self.ERROR_RED};
            }}
            
            QLabel {{
                color: {self.ERROR_RED};
                font-size: 12pt;
                padding: 20px;
            }}
            
            QPushButton {{
                background-color: {self.ERROR_RED_DARK};
                color: {self.ERROR_RED};
                border: 2px solid {self.ERROR_RED_DIM};
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
                min-width: 100px;
            }}
            
            QPushButton:hover {{
                background-color: {self.ERROR_RED_DIM};
                color: {self.ERROR_BLACK};
            }}
            
            QPushButton:pressed {{
                background-color: {self.ERROR_RED};
                color: {self.ERROR_BLACK};
            }}
        """)
    
    def _setup_ui(self, message: str):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Error title
        title_label = QLabel("⚠ ERROR ⚠")
        title_label.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Error message
        message_label = QLabel(message)
        message_label.setFont(QFont("Courier New", 12, QFont.Weight.Bold))
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message_label.setWordWrap(True)
        layout.addWidget(message_label)
        
        # OK button
        ok_btn = QPushButton("GOT IT, DUMBASS")
        ok_btn.clicked.connect(self.accept)
        layout.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)
