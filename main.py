"""
Nova Memory System - Matrix Themed GUI
Main Application Entry Point
"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QInputDialog
from PyQt6.QtGui import QFont
from gui.create_database_dialog import CreateDatabaseDialog
from gui.add_table_dialog import AddTableDialog
from database_manager import DatabaseManager


class NovaMemoryApp(QMainWindow):
    """Main application that loads UI and connects to DatabaseManager"""
    
    def __init__(self, db_path: Path):
        super().__init__()
        self.db_path = db_path
        self.db_manager = DatabaseManager(db_path)
        
        # Load the generated UI file
        # Your C# conversion script generates the .py file in the gui folder
        from gui.main_window import Ui_NovaMemoryWindow
        self.ui = Ui_NovaMemoryWindow()
        self.ui.setupUi(self)
        
        # Now all widgets are accessible via self.ui.widget_name
        # Map them to self for cleaner code
        self.db_list_widget = self.ui.db_list_widget
        self.btn_create_db = self.ui.btn_create_db
        self.btn_add_table = self.ui.btn_add_table
        self.btn_delete_table = self.ui.btn_delete_table
        self.btn_refresh = self.ui.btn_refresh
        self.orig_db_assign_btn = self.ui.orig_db_assign_btn
        self.orig_db_name_label = self.ui.orig_db_name_label
        self.table_select_label = self.ui.table_select_label
        self.table_combo = self.ui.table_combo
        self.start_id_label = self.ui.start_id_label
        self.start_id_input = self.ui.start_id_input
        self.end_id_label = self.ui.end_id_label
        self.end_id_input = self.ui.end_id_input
        self.dest_db_assign_btn = self.ui.dest_db_assign_btn
        self.dest_db_name_label = self.ui.dest_db_name_label
        self.merge_btn = self.ui.merge_btn
        self.reset_btn = self.ui.reset_btn
        self.btnGodMode = self.ui.btnGodMode
        
        # HTTP Server controls (add these to .ui file)
        self.btn_start_server = self.ui.btn_start_server
        self.btn_stop_server = self.ui.btn_stop_server
        self.lbl_server_status = self.ui.lbl_server_status
        self.txt_server_log = self.ui.txt_server_log
        
        # Initialize HTTP server
        from http_server import MemoryHTTPServer
        self.http_server = MemoryHTTPServer(db_path, port=5010)
        self.http_server.set_activity_callback(self._log_server_activity)
        
        # Store selected databases for transfer
        self.selected_orig_db = None
        self.selected_dest_db = None
        
        # Connect all signals
        self._connect_signals()
        
        # Load initial data
        self._load_databases()
    
    def _connect_signals(self):
        """Connect all button signals to their handlers"""
        # Database list buttons
        self.btn_create_db.clicked.connect(self._on_create_database)
        self.btn_add_table.clicked.connect(self._on_add_table)
        self.btn_delete_table.clicked.connect(self._on_delete_table)
        self.btn_refresh.clicked.connect(self._load_databases)
        
        # Database selection
        self.db_list_widget.itemSelectionChanged.connect(self._on_database_selected)
        
        # Data transfer buttons
        self.orig_db_assign_btn.clicked.connect(self._assign_original_database)
        self.dest_db_assign_btn.clicked.connect(self._assign_destination_database)
        self.merge_btn.clicked.connect(self._on_merge)
        self.reset_btn.clicked.connect(self._reset_transfer_panel)
        
        # HTTP Server buttons
        self.btn_start_server.clicked.connect(self._start_http_server)
        self.btn_stop_server.clicked.connect(self._stop_http_server)
        self.btn_stop_server.setEnabled(False)  # Initially disabled

        # God Mode Buttons
        self.btnGodMode.clicked.connect(self._open_god_mode)

    def _load_databases(self):
        """Load all databases into the list widget"""
        self.db_list_widget.clear()
        
        db_files = self.db_manager.get_all_databases()
        
        if not db_files:
            self.db_list_widget.addItem("// NO DATABASES FOUND")
        else:
            for db_file in db_files:
                self.db_list_widget.addItem(f"▸ {db_file}")
    
    def _on_database_selected(self):
        """Handle database selection"""
        selected_items = self.db_list_widget.selectedItems()
        if selected_items:
            db_name = selected_items[0].text().replace("▸ ", "")
            print(f"Selected database: {db_name}")
    
    def _on_create_database(self):
        """Handle create database button"""
        dialog = CreateDatabaseDialog(self)
        
        if dialog.exec():
            result = dialog.get_result()
            db_name = result["name"]
            columns = result["columns"]
            
            print(f"Creating database: {db_name}")
            print(f"Selected columns: {columns}")
            
            success, message = self.db_manager.create_database(db_name, columns)
            
            if success:
                self._load_databases()
                QMessageBox.information(self, 'Success', message)
            else:
                if "already exists" in message:
                    reply = QMessageBox.question(
                        self,
                        'Database Exists',
                        f'{message} Overwrite?',
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        import os
                        os.remove(self.db_path / db_name)
                        success, message = self.db_manager.create_database(db_name, columns)
                        if success:
                            self._load_databases()
                            QMessageBox.information(self, 'Success', message)
                        else:
                            QMessageBox.critical(self, 'Error', message)
                else:
                    QMessageBox.critical(self, 'Error', message)
    
    def _on_add_table(self):
        """Handle add table button"""
        selected_items = self.db_list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, 'No Database Selected', 'Please select a database first!')
            return
        
        db_name = selected_items[0].text().replace("▸ ", "")
        
        dialog = AddTableDialog(self)
        if not dialog.exec():
            return
        
        new_table_name = dialog.get_table_name()
        
        success, message = self.db_manager.add_table(db_name, new_table_name)
        
        if success:
            QMessageBox.information(self, 'Success', message)
        else:
            QMessageBox.critical(self, 'Error', message)
    
    def _on_delete_table(self):
        """Handle delete table button"""
        selected_items = self.db_list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, 'No Database Selected', 'Please select a database first!')
            return
        
        db_name = selected_items[0].text().replace("▸ ", "")
        
        tables = self.db_manager.get_tables(db_name)
        
        if not tables:
            QMessageBox.warning(self, 'No Tables', f'No tables found in "{db_name}"!')
            return
        
        table_to_delete, ok = QInputDialog.getItem(
            self,
            'Delete Table',
            f'Select table to delete from "{db_name}":',
            tables,
            0,
            False
        )
        
        if not ok:
            return
        
        reply = QMessageBox.question(
            self,
            'Confirm Deletion',
            f'Are you sure you want to delete table "{table_to_delete}" from "{db_name}"?\n\nThis action cannot be undone!',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.No:
            return
        
        success, message = self.db_manager.delete_table(db_name, table_to_delete)
        
        if success:
            QMessageBox.information(self, 'Success', message)
        else:
            QMessageBox.critical(self, 'Error', message)
    
    def _assign_original_database(self):
        """Assign selected database as original"""
        selected_items = self.db_list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, 'No Database Selected', 'Please select a database from the list first!')
            return
        
        db_name = selected_items[0].text().replace("▸ ", "")
        self.selected_orig_db = db_name
        
        # Update UI
        self.orig_db_assign_btn.setVisible(False)
        self.orig_db_name_label.setText(db_name)
        self.orig_db_name_label.setVisible(True)
        
        # Load tables
        self._load_tables_for_original_db(db_name)
        
        # Show table selection UI
        self.table_select_label.setVisible(True)
        self.table_combo.setVisible(True)
        self.start_id_label.setVisible(True)
        self.start_id_input.setVisible(True)
        self.end_id_label.setVisible(True)
        self.end_id_input.setVisible(True)
        
        self._check_merge_ready()
    
    def _assign_destination_database(self):
        """Assign selected database as destination"""
        selected_items = self.db_list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, 'No Database Selected', 'Please select a database from the list first!')
            return
        
        db_name = selected_items[0].text().replace("▸ ", "")
        
        if db_name == self.selected_orig_db:
            QMessageBox.warning(self, 'Same Database', 'Destination database cannot be the same as original database!')
            return
        
        self.selected_dest_db = db_name
        
        # Update UI
        self.dest_db_assign_btn.setVisible(False)
        self.dest_db_name_label.setText(db_name)
        self.dest_db_name_label.setVisible(True)
        
        self._check_merge_ready()
    
    def _load_tables_for_original_db(self, db_name: str):
        """Load tables into dropdown"""
        tables = self.db_manager.get_tables(db_name)
        self.table_combo.clear()
        self.table_combo.addItems(tables)
    
    def _check_merge_ready(self):
        """Enable merge button if both databases assigned"""
        if self.selected_orig_db and self.selected_dest_db:
            self.merge_btn.setEnabled(True)
        else:
            self.merge_btn.setEnabled(False)
    
    def _on_merge(self):
        """Handle merge button"""
        orig_db = self.selected_orig_db
        dest_db = self.selected_dest_db
        table_name = self.table_combo.currentText()
        start_id = self.start_id_input.text().strip()
        end_id = self.end_id_input.text().strip()
        
        if not table_name:
            QMessageBox.warning(self, 'Missing Info', 'Please select a table!')
            return
        
        if not start_id or not end_id:
            QMessageBox.warning(self, 'Missing Info', 'Please enter Start ID and End ID!')
            return
        
        try:
            start_id_int = int(start_id)
            end_id_int = int(end_id)
            
            if start_id_int > end_id_int:
                QMessageBox.warning(self, 'Invalid Range', 'Start ID must be less than or equal to End ID!')
                return
        except ValueError:
            QMessageBox.warning(self, 'Invalid Input', 'Start ID and End ID must be numbers!')
            return
        
        reply = QMessageBox.question(
            self,
            'Confirm Merge',
            f'Merge data from:\n'
            f'  Database: {orig_db}\n'
            f'  Table: {table_name}\n'
            f'  IDs: {start_id} to {end_id}\n\n'
            f'Into:\n'
            f'  Database: {dest_db}\n'
            f'  Table: memories\n\n'
            f'New sequential IDs will be generated.\n'
            f'Continue?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.No:
            return
        
        self._perform_merge(orig_db, table_name, start_id_int, end_id_int, dest_db)
    
    def _perform_merge(self, orig_db: str, table_name: str, start_id: int, end_id: int, dest_db: str):
        """Perform the merge operation"""
        success, message, count = self.db_manager.merge_data(
            orig_db, table_name, start_id, end_id, dest_db
        )
        
        if success:
            QMessageBox.information(self, 'Success', message)
            self._reset_transfer_panel()
        else:
            QMessageBox.critical(self, 'Merge Failed', message)
    
    def _reset_transfer_panel(self):
        """Reset the transfer panel"""
        self.selected_orig_db = None
        self.orig_db_assign_btn.setVisible(True)
        self.orig_db_name_label.setVisible(False)
        self.orig_db_name_label.setText("")
        
        self.table_select_label.setVisible(False)
        self.table_combo.setVisible(False)
        self.table_combo.clear()
        
        self.start_id_label.setVisible(False)
        self.start_id_input.setVisible(False)
        self.start_id_input.clear()
        
        self.end_id_label.setVisible(False)
        self.end_id_input.setVisible(False)
        self.end_id_input.clear()
        
        self.selected_dest_db = None
        self.dest_db_assign_btn.setVisible(True)
        self.dest_db_name_label.setVisible(False)
        self.dest_db_name_label.setText("")
        
        self.merge_btn.setEnabled(False)
        
        print("✅ Transfer panel reset")
    
    # ========== GOD MODE METHODS ==========
    
    def _open_god_mode(self):
        """Open God Mode window"""
        from gui.god_mode_window import GodModeWindow
        self.god_mode_window = GodModeWindow(self.db_path, self.db_manager, self)
        self.god_mode_window.show()
    
    # ========== HTTP SERVER METHODS ==========
    
    def _start_http_server(self):
        """Start the HTTP API server"""
        success = self.http_server.start()
        if success:
            self.btn_start_server.setEnabled(False)
            self.btn_stop_server.setEnabled(True)
            self.lbl_server_status.setText("Server: RUNNING")
            self.lbl_server_status.setStyleSheet("color: #00FF41; font-weight: bold;")
            self._log_server_activity("✅ HTTP Server started on http://127.0.0.1:5010")
        else:
            QMessageBox.warning(self, 'Server Error', 'Server is already running!')
    
    def _stop_http_server(self):
        """Stop the HTTP API server"""
        success = self.http_server.stop()
        if success:
            self.btn_start_server.setEnabled(True)
            self.btn_stop_server.setEnabled(False)
            self.lbl_server_status.setText("Server: STOPPED")
            self.lbl_server_status.setStyleSheet("color: #FF4141; font-weight: bold;")
            self._log_server_activity("❌ HTTP Server stopped")
        else:
            QMessageBox.warning(self, 'Server Error', 'Server is not running!')
    
    def _log_server_activity(self, message: str):
        """Log server activity to the text widget"""
        self.txt_server_log.append(message)
        # Auto-scroll to bottom
        scrollbar = self.txt_server_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


def main():
    app = QApplication(sys.argv)
    
    # Set global Matrix font
    font = QFont("Courier New", 10)
    app.setFont(font)
    
    # Database directory
    db_path = Path("F:/AI_Family/Nova_Memory/Databases")
    
    # Create and show main window
    window = NovaMemoryApp(db_path)
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
