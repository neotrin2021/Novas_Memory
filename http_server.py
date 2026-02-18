"""
Nova Memory System - HTTP API Server
Exposes DatabaseManager methods as REST API endpoints for MCP integration
"""
from pathlib import Path
from typing import Optional
from flask import Flask, request, jsonify
from database_manager import DatabaseManager
import threading
import logging

# Disable Flask's default logging
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)


class MemoryHTTPServer:
    """HTTP server that exposes DatabaseManager as REST API"""
    
    def __init__(self, db_path: Path, port: int = 5010):
        """
        Initialize HTTP server
        
        Args:
            db_path: Path to Databases folder
            port: Port to run server on (default: 5010)
        """
        self.db_path = db_path
        self.port = port
        self.db_manager = DatabaseManager(db_path)
        self.app = Flask(__name__)
        self.server_thread = None
        self.is_running = False
        
        # Setup routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup all API routes"""
        
        @self.app.route('/api/list_databases', methods=['GET'])
        def list_databases():
            """List all available databases"""
            self._log_activity("Listing databases")
            databases = self.db_manager.get_all_databases()
            return jsonify({
                "success": True,
                "databases": databases,
                "count": len(databases)
            })
        
        @self.app.route('/api/list_tables', methods=['GET'])
        def list_tables():
            """List tables in a database"""
            db_name = request.args.get('db_name')
            if not db_name:
                return jsonify({"success": False, "error": "db_name parameter required"}), 400
            
            self._log_activity(f"Listing tables in '{db_name}'")
            tables = self.db_manager.get_tables(db_name)
            return jsonify({
                "success": True,
                "database": db_name,
                "tables": tables,
                "count": len(tables)
            })
        
        @self.app.route('/api/fetch_memories', methods=['POST'])
        def fetch_memories():
            """Fetch data from a table with optional limit and offset"""
            data = request.get_json()
            db_name = data.get('db_name')
            table_name = data.get('table_name')
            limit = data.get('limit')  # Optional
            offset = data.get('offset')  # Optional
            
            if not db_name or not table_name:
                return jsonify({"success": False, "error": "db_name and table_name required"}), 400
            
            limit_info = f" (limit: {limit})" if limit else ""
            offset_info = f" (offset: {offset})" if offset else ""
            self._log_activity(f"Fetching memories from '{db_name}' table '{table_name}'{limit_info}{offset_info}")
            
            success, message, memories, columns = self.db_manager.fetch_table_data(
                db_name, table_name, limit=limit, offset=offset
            )
            
            if not success:
                return jsonify({"success": False, "error": message}), 500
            
            return jsonify({
                "success": True,
                "database": db_name,
                "table": table_name,
                "data": memories,
                "columns": columns,
                "count": len(memories)
            })
        
        @self.app.route('/api/add_memory', methods=['POST'])
        def add_memory():
            """Add a new memory entry"""
            data = request.get_json()
            db_name = data.get('db_name')
            table_name = data.get('table_name')
            memory_data = data.get('data')
            
            if not db_name or not table_name or not memory_data:
                return jsonify({"success": False, "error": "db_name, table_name, and data required"}), 400
            
            self._log_activity(f"Adding memory to '{db_name}' table '{table_name}'")
            success, message, new_id = self.db_manager.add_entry(db_name, table_name, memory_data)
            
            return jsonify({
                "success": success,
                "message": message,
                "new_id": new_id if success else None
            })
        
        @self.app.route('/api/update_memory', methods=['POST'])
        def update_memory():
            """Update an existing memory entry"""
            data = request.get_json()
            db_name = data.get('db_name')
            table_name = data.get('table_name')
            entry_id = data.get('entry_id')
            updates = data.get('updates')
            
            if not db_name or not table_name or entry_id is None or not updates:
                return jsonify({"success": False, "error": "db_name, table_name, entry_id, and updates required"}), 400
            
            self._log_activity(f"Updating memory ID {entry_id} in '{db_name}' table '{table_name}'")
            success, message = self.db_manager.update_entry(db_name, table_name, entry_id, updates)
            
            return jsonify({
                "success": success,
                "message": message
            })
        
        @self.app.route('/api/delete_memory', methods=['POST'])
        def delete_memory():
            """Delete a memory entry"""
            data = request.get_json()
            db_name = data.get('db_name')
            table_name = data.get('table_name')
            entry_id = data.get('entry_id')
            
            if not db_name or not table_name or entry_id is None:
                return jsonify({"success": False, "error": "db_name, table_name, and entry_id required"}), 400
            
            self._log_activity(f"Deleting memory ID {entry_id} from '{db_name}' table '{table_name}'")
            success, message = self.db_manager.delete_entry(db_name, table_name, entry_id)
            
            return jsonify({
                "success": success,
                "message": message
            })
        
        @self.app.route('/api/archive_month', methods=['POST'])
        def archive_month():
            """Archive current month and create fresh database"""
            data = request.get_json()
            db_name = data.get('db_name', 'Novas_Memory.db')
            
            self._log_activity(f"Archiving month for '{db_name}'")
            success, message = self.db_manager.archive_and_create_new_month(db_name)
            
            return jsonify({
                "success": success,
                "message": message
            })
        
        @self.app.route('/api/merge_data', methods=['POST'])
        def merge_data():
            """Merge data between databases"""
            data = request.get_json()
            source_db = data.get('source_db')
            source_table = data.get('source_table')
            dest_db = data.get('dest_db')
            start_id = data.get('start_id')
            end_id = data.get('end_id')
            
            if not all([source_db, source_table, dest_db, start_id is not None, end_id is not None]):
                return jsonify({"success": False, "error": "All merge parameters required"}), 400
            
            self._log_activity(f"Merging data from '{source_db}.{source_table}' to '{dest_db}'")
            success, message, count = self.db_manager.merge_data(
                source_db, source_table, start_id, end_id, dest_db
            )
            
            return jsonify({
                "success": success,
                "message": message,
                "records_merged": count
            })
        
        @self.app.route('/api/create_database', methods=['POST'])
        def create_database():
            """Create a new database with specified columns"""
            data = request.get_json()
            db_name = data.get('db_name')
            columns = data.get('columns')
            
            if not db_name or not columns:
                return jsonify({"success": False, "error": "db_name and columns required"}), 400
            
            self._log_activity(f"Creating database '{db_name}' with columns: {columns}")
            success, message = self.db_manager.create_database(db_name, columns)
            
            return jsonify({
                "success": success,
                "message": message
            })
        
        @self.app.route('/api/add_table', methods=['POST'])
        def add_table():
            """Add a new table to an existing database"""
            data = request.get_json()
            db_name = data.get('db_name')
            table_name = data.get('table_name')
            
            if not db_name or not table_name:
                return jsonify({"success": False, "error": "db_name and table_name required"}), 400
            
            self._log_activity(f"Adding table '{table_name}' to database '{db_name}'")
            success, message = self.db_manager.add_table(db_name, table_name)
            
            return jsonify({
                "success": success,
                "message": message
            })
        
        @self.app.route('/api/delete_table', methods=['POST'])
        def delete_table():
            """Delete a table from a database"""
            data = request.get_json()
            db_name = data.get('db_name')
            table_name = data.get('table_name')
            
            if not db_name or not table_name:
                return jsonify({"success": False, "error": "db_name and table_name required"}), 400
            
            self._log_activity(f"Deleting table '{table_name}' from database '{db_name}'")
            success, message = self.db_manager.delete_table(db_name, table_name)
            
            return jsonify({
                "success": success,
                "message": message
            })
        
        @self.app.route('/api/status', methods=['GET'])
        def status():
            """Server status check"""
            return jsonify({
                "success": True,
                "status": "running",
                "database_path": str(self.db_path)
            })
    
    def _log_activity(self, message: str):
        """
        Log server activity (will be connected to GUI signal)
        
        Args:
            message: Activity message to log
        """
        print(f"[HTTP Server] {message}")
        # This will be replaced with a signal emission to update GUI
        if hasattr(self, 'activity_callback'):
            self.activity_callback(message)
    
    def set_activity_callback(self, callback):
        """
        Set callback function for activity logging
        
        Args:
            callback: Function to call with activity messages
        """
        self.activity_callback = callback
    
    def start(self):
        """Start the HTTP server in a background thread"""
        if self.is_running:
            print("[HTTP Server] Already running!")
            return False
        
        def run_server():
            self.app.run(host='127.0.0.1', port=self.port, debug=False, use_reloader=False)
        
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        self.is_running = True
        self._log_activity("Server started on http://127.0.0.1:5010")
        return True
    
    def stop(self):
        """Stop the HTTP server"""
        if not self.is_running:
            print("[HTTP Server] Not running!")
            return False
        
        # Flask doesn't have a clean shutdown method, so we just mark it as stopped
        # The daemon thread will die when the main program exits
        self.is_running = False
        self._log_activity("Server stopped")
        return True
