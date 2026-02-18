"""
Create Database Dialog
Matrix-themed popup for creating new databases with column selection
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QCheckBox, QPushButton, QGroupBox,
    QScrollArea, QWidget, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from gui.error_dialog import ErrorDialog


class CreateDatabaseDialog(QDialog):
    """Dialog for creating a new database with custom columns"""
    
    # Matrix color scheme (matching main window)
    MATRIX_BLACK = "#000000"
    MATRIX_GREEN = "#00FF41"
    MATRIX_GREEN_DIM = "#008F11"
    MATRIX_GREEN_DARK = "#003B00"
    
    # Available column options
    COLUMN_OPTIONS = {
        "id": {"label": "ID (auto-increment)", "auto": True, "default": True},
        "timestamp": {"label": "Timestamp (auto)", "auto": True, "default": True},
        "content": {"label": "Content", "auto": False, "default": True},
        "context": {"label": "Context", "auto": False, "default": False},
        "tags": {"label": "Tags", "auto": False, "default": False},
        "importance": {"label": "Importance", "auto": False, "default": False},
        "step": {"label": "Step", "auto": False, "default": False},
        "what": {"label": "What", "auto": False, "default": False},
        "error": {"label": "Error", "auto": False, "default": False},
        "steps_taken": {"label": "Steps_Taken", "auto": False, "default": False},
        "tested": {"label": "Tested", "auto": False, "default": False},
        "success": {"label": "Success", "auto": False, "default": False},
    }
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Database")
        self.setMinimumWidth(600)
        self.setMinimumHeight(600)
        
        # Store selected columns and order inputs
        self.column_checkboxes = {}
        self.order_spinboxes = {}
        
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
            
            QCheckBox {{
                color: {self.MATRIX_GREEN};
                font-size: 10pt;
                spacing: 8px;
            }}
            
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 3px;
                background-color: {self.MATRIX_BLACK};
            }}
            
            QCheckBox::indicator:checked {{
                background-color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN};
            }}
            
            QCheckBox::indicator:hover {{
                border: 2px solid {self.MATRIX_GREEN};
            }}
            
            QSpinBox {{
                background-color: {self.MATRIX_BLACK};
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 3px;
                padding: 5px;
                font-size: 10pt;
                min-width: 60px;
            }}
            
            QSpinBox:disabled {{
                background-color: {self.MATRIX_GREEN_DARK};
                color: {self.MATRIX_GREEN_DIM};
                border: 2px solid {self.MATRIX_GREEN_DARK};
            }}
            
            QSpinBox:focus {{
                border: 2px solid {self.MATRIX_GREEN};
            }}
            
            QSpinBox::up-button, QSpinBox::down-button {{
                background-color: {self.MATRIX_GREEN_DARK};
                border: 1px solid {self.MATRIX_GREEN_DIM};
            }}
            
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
                background-color: {self.MATRIX_GREEN_DIM};
            }}
            
            QGroupBox {{
                color: {self.MATRIX_GREEN};
                border: 2px solid {self.MATRIX_GREEN_DIM};
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-size: 11pt;
                font-weight: bold;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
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
            
            QScrollArea {{
                border: none;
                background-color: {self.MATRIX_BLACK};
            }}
        """)
    
    def _setup_ui(self):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Title
        title_label = QLabel("// CREATE NEW DATABASE")
        title_label.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # Database name input
        name_label = QLabel("Database Name:")
        layout.addWidget(name_label)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter database name (e.g., My_Project)")
        layout.addWidget(self.name_input)
        
        # Column selection group
        column_group = QGroupBox("Select Columns (ID=0, Timestamp=Last)")
        column_layout = QVBoxLayout()
        
        # Add checkboxes with order spinboxes for each column option
        for col_key, col_info in self.COLUMN_OPTIONS.items():
            # Create horizontal layout for checkbox + spinbox
            row_layout = QHBoxLayout()
            
            checkbox = QCheckBox(col_info["label"])
            checkbox.setChecked(col_info["default"])
            
            # Disable auto columns (they're always included)
            if col_info["auto"]:
                checkbox.setEnabled(False)
            
            self.column_checkboxes[col_key] = checkbox
            row_layout.addWidget(checkbox)
            
            # Add spinbox for ordering (except for auto columns)
            if not col_info["auto"]:
                row_layout.addStretch()
                
                order_label = QLabel("Order:")
                order_label.setStyleSheet("font-size: 9pt;")
                row_layout.addWidget(order_label)
                
                spinbox = QSpinBox()
                spinbox.setMinimum(0)
                spinbox.setMaximum(20)
                spinbox.setValue(0)
                spinbox.setSpecialValueText("--")  # Show -- when value is 0

                # Disable spinbox if checkbox is not checked
                spinbox.setEnabled(checkbox.isChecked())

                # Connect checkbox to enable/disable spinbox
                checkbox.stateChanged.connect(
                    lambda state, sb=spinbox: self._toggle_spinbox(state, sb)
                )

                self.order_spinboxes[col_key] = spinbox
                row_layout.addWidget(spinbox)
            
            column_layout.addLayout(row_layout)
        
        column_group.setLayout(column_layout)
        layout.addWidget(column_group)
        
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
    
    def _toggle_spinbox(self, state, spinbox):
        """Enable/disable spinbox based on checkbox state"""
        from PyQt6.QtCore import Qt
        
        if state == Qt.CheckState.Checked.value:
            spinbox.setEnabled(True)
        else:
            spinbox.setEnabled(False)
            spinbox.setValue(0)  # Reset to -- when unchecked
    
    def _on_create(self):
        """Handle create button click with validation"""
        db_name = self.name_input.text().strip()
        
        # VALIDATION 1: Check if database name is provided
        if not db_name:
            error_dialog = ErrorDialog("HEY FUCKHEAD, YOU FORGOT THE DATABASE NAME!", self)
            error_dialog.exec()
            return
        
        # Add .db extension if not present
        if not db_name.endswith('.db'):
            db_name += '.db'
        
        # Get selected columns with their order numbers
        selected_columns = []
        order_map = {}  # {order_number: column_key}
        
        for col_key, checkbox in self.column_checkboxes.items():
            col_info = self.COLUMN_OPTIONS[col_key]
            
            # Auto columns are always included
            if col_info["auto"]:
                if col_key == "id":
                    selected_columns.append((col_key, 0))  # ID is always first (position 0)
                continue
            
            # Check if column is selected
            if checkbox.isChecked():
                order_num = self.order_spinboxes[col_key].value()
                
                # VALIDATION 2: Check if order number is set (not 0/---)
                if order_num == 0:
                    error_dialog = ErrorDialog(
                        f"HEY FUCKHEAD, YOU FORGOT TO NUMBER THE '{col_info['label']}' COLUMN!", 
                        self
                    )
                    error_dialog.exec()
                    return
                
                # VALIDATION 3: Check for duplicate order numbers
                if order_num in order_map:
                    error_dialog = ErrorDialog(
                        f"HEY FUCKHEAD, YOU USED ORDER NUMBER {order_num} TWICE!\n"
                        f"('{order_map[order_num]}' and '{col_info['label']}')",
                        self
                    )
                    error_dialog.exec()
                    return
                
                order_map[order_num] = col_info['label']
                selected_columns.append((col_key, order_num))
        
        # VALIDATION 4: Check if we have any user-selected columns
        if len(selected_columns) == 1:  # Only ID, no user columns
            error_dialog = ErrorDialog(
                "HEY FUCKHEAD, YOU NEED TO SELECT AT LEAST ONE COLUMN!",
                self
            )
            error_dialog.exec()
            return
        
        # VALIDATION 5: Check for sequential numbering (1, 2, 3, ...)
        order_numbers = sorted([num for _, num in selected_columns if num > 0])
        expected_sequence = list(range(1, len(order_numbers) + 1))
        if order_numbers != expected_sequence:
            error_dialog = ErrorDialog(
                f"HEY FUCKHEAD, NUMBER THEM SEQUENTIALLY!\n"
                f"You used: {order_numbers}\n"
                f"Should be: {expected_sequence}",
                self
            )
            error_dialog.exec()
            return
        
        # Sort columns by order number
        selected_columns.sort(key=lambda x: x[1])
        
        # Add timestamp as the last column
        selected_columns.append(("timestamp", 999))  # Timestamp always last
        
        # Store the result
        self.database_name = db_name
        self.selected_columns = [col for col, _ in selected_columns]
        
        # Accept the dialog
        self.accept()
    
    def get_result(self):
        """Get the database creation result"""
        return {
            "name": self.database_name,
            "columns": self.selected_columns
        }
