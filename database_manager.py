"""
Nova Memory System - Database Manager
All database operations separated from GUI code
"""
import sqlite3
from pathlib import Path
from typing import List, Dict, Tuple, Optional


class DatabaseManager:
    """Handles all database operations for Nova Memory System"""
    
    def __init__(self, db_path: Path):
        """
        Initialize DatabaseManager
        
        Args:
            db_path: Path to the Databases folder
        """
        self.db_path = db_path
        
        # Ensure database directory exists
        if not self.db_path.exists():
            self.db_path.mkdir(parents=True, exist_ok=True)
    
    def get_all_databases(self) -> List[str]:
        """
        Get list of all database files in the Databases folder
        
        Returns:
            List of database filenames
        """
        db_files = sorted(self.db_path.glob("*.db"))
        return [db_file.name for db_file in db_files]
    
    def create_database(self, db_name: str, columns: List[str]) -> Tuple[bool, str]:
        """
        Create a new SQLite database with specified columns
        
        Args:
            db_name: Name of the database file (e.g., "My_Project.db")
            columns: List of column names in order (e.g., ['id', 'content', 'tags', 'timestamp'])
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Full path to database
            db_path = self.db_path / db_name
            
            # Check if database already exists
            if db_path.exists():
                return False, f'Database "{db_name}" already exists!'
            
            # Column type mapping
            column_types = {
                'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
                'timestamp': "DATETIME DEFAULT (datetime('now', 'localtime'))",
                'content': 'TEXT',
                'context': 'TEXT',
                'tags': 'TEXT',
                'importance': 'INTEGER',
                'step': 'TEXT',
                'what': 'TEXT',
                'error': 'TEXT',
                'steps_taken': 'TEXT',
                'tested': 'TEXT',
                'success': 'TEXT'
            }
            
            # Build column definitions
            column_defs = []
            for col in columns:
                col_def = column_types.get(col, 'TEXT')  # Default to TEXT if unknown
                
                # Special handling for auto columns
                if col == 'id':
                    column_defs.append(f'{col} {col_def}')
                elif col == 'timestamp':
                    column_defs.append(f'{col} {col_def}')
                else:
                    # Capitalize column names for consistency (except id and timestamp)
                    formatted_col = col.capitalize() if col.islower() else col
                    column_defs.append(f'{formatted_col} {col_def}')
            
            # Create SQL statement
            create_table_sql = f"CREATE TABLE IF NOT EXISTS memories ({', '.join(column_defs)})"
            
            # Connect and create database
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(create_table_sql)
            conn.commit()
            conn.close()
            
            print(f"✅ Database created: {db_path}")
            print(f"✅ SQL: {create_table_sql}")
            
            return True, f'Database "{db_name}" created successfully!'
            
        except Exception as e:
            print(f"❌ Database creation failed: {e}")
            return False, f'Failed to create database: {str(e)}'
    
    def get_tables(self, db_name: str) -> List[str]:
        """
        Get list of all tables in a database
        
        Args:
            db_name: Name of the database file
            
        Returns:
            List of table names
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            return tables
            
        except Exception as e:
            print(f"❌ Failed to get tables: {e}")
            return []
    
    def add_table(self, db_name: str, new_table_name: str) -> Tuple[bool, str]:
        """
        Add a new table to an existing database by copying schema from first table
        
        Args:
            db_name: Name of the database file
            new_table_name: Name for the new table
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get list of existing tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            if not tables:
                conn.close()
                return False, f'No tables found in "{db_name}" to copy schema from!'
            
            # Use first table as template (or "memories" if it exists)
            template_table = "memories" if "memories" in tables else tables[0]
            
            # Get schema from template table
            cursor.execute(f"PRAGMA table_info({template_table})")
            columns = cursor.fetchall()
            
            # Build CREATE TABLE statement
            column_defs = []
            for col in columns:
                col_name = col[1]  # Column name
                col_type = col[2]  # Column type
                col_notnull = col[3]  # NOT NULL constraint
                col_default = col[4]  # Default value
                col_pk = col[5]  # Primary key
                
                col_def = f"{col_name} {col_type}"
                
                if col_pk:
                    col_def += " PRIMARY KEY"
                    if "AUTOINCREMENT" in col_type.upper() or col_name.lower() == "id":
                        col_def += " AUTOINCREMENT"
                
                if col_notnull and not col_pk:
                    col_def += " NOT NULL"
                
                if col_default is not None:
                    col_def += f" DEFAULT {col_default}"
                
                column_defs.append(col_def)
            
            create_sql = f"CREATE TABLE {new_table_name} ({', '.join(column_defs)})"
            
            # Create new table
            cursor.execute(create_sql)
            conn.commit()
            conn.close()
            
            print(f"✅ Table created: {new_table_name}")
            print(f"✅ SQL: {create_sql}")
            
            return True, f'Table "{new_table_name}" created in "{db_name}"!\nSchema copied from "{template_table}".'
            
        except Exception as e:
            print(f"❌ Table creation failed: {e}")
            return False, f'Failed to create table: {str(e)}'
    
    def delete_table(self, db_name: str, table_name: str) -> Tuple[bool, str]:
        """
        Delete a table from a database
        
        Args:
            db_name: Name of the database file
            table_name: Name of the table to delete
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"DROP TABLE {table_name}")
            conn.commit()
            conn.close()
            
            print(f"✅ Table deleted: {table_name} from {db_name}")
            
            return True, f'Table "{table_name}" deleted from "{db_name}"!'
            
        except Exception as e:
            print(f"❌ Table deletion failed: {e}")
            return False, f'Failed to delete table: {str(e)}'
    
    def merge_data(
        self,
        orig_db: str,
        table_name: str,
        start_id: int,
        end_id: int,
        dest_db: str
    ) -> Tuple[bool, str, int]:
        """
        Merge data from one database table to another
        
        Args:
            orig_db: Source database filename
            table_name: Source table name
            start_id: Starting ID to copy
            end_id: Ending ID to copy
            dest_db: Destination database filename
            
        Returns:
            Tuple of (success: bool, message: str, records_copied: int)
        """
        try:
            # Connect to both databases
            orig_path = self.db_path / orig_db
            dest_path = self.db_path / dest_db
            
            orig_conn = sqlite3.connect(orig_path)
            orig_conn.row_factory = sqlite3.Row
            orig_cursor = orig_conn.cursor()
            
            dest_conn = sqlite3.connect(dest_path)
            dest_cursor = dest_conn.cursor()
            
            # Get column names from original table
            orig_cursor.execute(f"PRAGMA table_info({table_name})")
            orig_columns = [col[1] for col in orig_cursor.fetchall()]
            
            # Get column names from destination table (memories)
            dest_cursor.execute("PRAGMA table_info(memories)")
            dest_columns = [col[1] for col in dest_cursor.fetchall()]
            
            # Find matching columns (excluding id)
            matching_columns = [col for col in orig_columns if col in dest_columns and col.lower() != 'id']
            
            if not matching_columns:
                orig_conn.close()
                dest_conn.close()
                return False, 'No matching columns found between source and destination tables!', 0
            
            # Fetch data from original database
            column_list = ', '.join(matching_columns)
            query = f"SELECT {column_list} FROM {table_name} WHERE id >= ? AND id <= ?"
            orig_cursor.execute(query, (start_id, end_id))
            rows = orig_cursor.fetchall()
            
            if not rows:
                orig_conn.close()
                dest_conn.close()
                return False, f'No data found in the specified ID range ({start_id} to {end_id})!', 0
            
            # Insert into destination database
            placeholders = ', '.join(['?' for _ in matching_columns])
            insert_query = f"INSERT INTO memories ({column_list}) VALUES ({placeholders})"
            
            inserted_count = 0
            for row in rows:
                values = [row[col] for col in matching_columns]
                dest_cursor.execute(insert_query, values)
                inserted_count += 1
            
            dest_conn.commit()
            
            # Close connections
            orig_conn.close()
            dest_conn.close()
            
            print(f"✅ Merged {inserted_count} records from {orig_db}.{table_name} to {dest_db}.memories")
            
            success_msg = (
                f'Successfully merged {inserted_count} records!\n\n'
                f'From: {orig_db} → {table_name}\n'
                f'To: {dest_db} → memories\n\n'
                f'New IDs were generated automatically.'
            )
            
            return True, success_msg, inserted_count
            
        except Exception as e:
            print(f"❌ Merge failed: {e}")
            return False, f'Error during merge: {str(e)}', 0
    
    # ========== GOD MODE METHODS ==========
    
    def fetch_table_data(self, db_name: str, table_name: str, limit: Optional[int] = None, offset: Optional[int] = None) -> Tuple[bool, str, List[Dict], List[str]]:
        """
        Fetch data from a specific table (GOD MODE)
        
        Args:
            db_name: Database filename
            table_name: Table name to fetch from
            limit: Optional maximum number of records to return (None = all records)
            offset: Optional number of records to skip (for pagination)
            
        Returns:
            Tuple of (success: bool, message: str, data: List[Dict], columns: List[str])
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get column names
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            
            # Build query with optional LIMIT and OFFSET
            query = f"SELECT * FROM {table_name} ORDER BY id DESC"
            
            if limit is not None:
                query += f" LIMIT {limit}"
                
            if offset is not None:
                query += f" OFFSET {offset}"
            
            # Fetch data
            cursor.execute(query)
            rows = cursor.fetchall()
            
            # Convert to list of dicts
            data = [dict(row) for row in rows]
            
            conn.close()
            
            limit_info = f" (limit: {limit})" if limit else ""
            offset_info = f" (offset: {offset})" if offset else ""
            print(f"✅ God Mode: Fetched {len(data)} records from {db_name}.{table_name}{limit_info}{offset_info}")
            
            return True, f'Fetched {len(data)} records', data, columns
            
        except Exception as e:
            print(f"❌ God Mode fetch failed: {e}")
            return False, f'Error fetching data: {str(e)}', [], []
    
    def update_entry(self, db_name: str, table_name: str, entry_id: int, updates: Dict) -> Tuple[bool, str]:
        """
        Update an existing entry in a table (GOD MODE)
        
        Args:
            db_name: Database filename
            table_name: Table name
            entry_id: ID of the entry to update
            updates: Dictionary of column_name: new_value pairs
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get valid columns from table (excluding id and timestamp)
            cursor.execute(f"PRAGMA table_info({table_name})")
            valid_columns = [col[1] for col in cursor.fetchall() if col[1].lower() not in ['id', 'timestamp']]
            
            # Check for invalid columns in updates
            invalid_columns = [col for col in updates.keys() if col not in valid_columns]
            if invalid_columns:
                conn.close()
                return False, f'Invalid columns: {", ".join(invalid_columns)}. Valid columns are: {", ".join(valid_columns)}'
            
            # Build UPDATE statement
            set_clause = ', '.join([f"{col} = ?" for col in updates.keys()])
            values = list(updates.values())
            values.append(entry_id)  # Add ID for WHERE clause
            
            query = f"UPDATE {table_name} SET {set_clause} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
            conn.close()
            
            print(f"✅ God Mode: Updated entry ID {entry_id} in {db_name}.{table_name}")
            
            return True, f'Entry ID {entry_id} updated successfully!'
            
        except Exception as e:
            print(f"❌ God Mode update failed: {e}")
            return False, f'Error updating entry: {str(e)}'
    
    def add_entry(self, db_name: str, table_name: str, data: Dict) -> Tuple[bool, str, int]:
        """
        Add a new entry to a table (GOD MODE)
        
        Args:
            db_name: Database filename
            table_name: Table name
            data: Dictionary of column_name: value pairs (excluding id and timestamp)
            
        Returns:
            Tuple of (success: bool, message: str, new_id: int)
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get valid columns from table (excluding id and timestamp)
            cursor.execute(f"PRAGMA table_info({table_name})")
            valid_columns = [col[1] for col in cursor.fetchall() if col[1].lower() not in ['id', 'timestamp']]
            
            # Check for invalid columns in data
            invalid_columns = [col for col in data.keys() if col not in valid_columns]
            if invalid_columns:
                conn.close()
                return False, f'Invalid columns: {", ".join(invalid_columns)}. Valid columns are: {", ".join(valid_columns)}', 0
            
            # Build INSERT statement
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?' for _ in data])
            values = list(data.values())
            
            query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
            cursor.execute(query, values)
            new_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            print(f"✅ God Mode: Added new entry ID {new_id} to {db_name}.{table_name}")
            
            return True, f'New entry added with ID {new_id}!', new_id
            
        except Exception as e:
            print(f"❌ God Mode add failed: {e}")
            return False, f'Error adding entry: {str(e)}', 0
    
    def delete_entry(self, db_name: str, table_name: str, entry_id: int) -> Tuple[bool, str]:
        """
        Delete an entry from a table (GOD MODE)
        
        Args:
            db_name: Database filename
            table_name: Table name
            entry_id: ID of the entry to delete
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            db_path = self.db_path / db_name
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            query = f"DELETE FROM {table_name} WHERE id = ?"
            cursor.execute(query, (entry_id,))
            conn.commit()
            conn.close()
            
            print(f"✅ God Mode: Deleted entry ID {entry_id} from {db_name}.{table_name}")
            
            return True, f'Entry ID {entry_id} deleted successfully!'
            
        except Exception as e:
            print(f"❌ God Mode delete failed: {e}")
            return False, f'Error deleting entry: {str(e)}'
    
    def archive_and_create_new_month(self, current_db_name: str = "Novas_Memory.db") -> Tuple[bool, str]:
        """
        Archive current month's database and create fresh one (GOD MODE)
        Renames current DB to [PreviousMonth][Year].db and creates new DB with same schema
        
        Args:
            current_db_name: Name of the current database (default: Novas_Memory.db)
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            from datetime import datetime
            
            current_db_path = self.db_path / current_db_name
            
            if not current_db_path.exists():
                return False, f'{current_db_name} does not exist!'
            
            # Get current date
            now = datetime.now()
            
            # Calculate PREVIOUS month for archive name
            if now.month == 1:
                # If January, previous month is December of last year
                prev_month_name = "December"
                prev_year = now.year - 1
            else:
                # Otherwise, just go back one month
                import calendar
                prev_month_name = calendar.month_name[now.month - 1]
                prev_year = now.year
            
            # New archive filename
            archive_name = f"{prev_month_name}{prev_year}.db"
            archive_path = self.db_path / archive_name
            
            # Check if archive already exists
            if archive_path.exists():
                return False, f'Archive {archive_name} already exists! Delete it first or rename manually.'
            
            # Get schema from current database before renaming
            conn = sqlite3.connect(current_db_path)
            cursor = conn.cursor()
            
            # Get all tables and their CREATE statements
            cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
            tables_schema = cursor.fetchall()
            conn.close()
            
            # Rename current database to archive
            current_db_path.rename(archive_path)
            print(f"✅ Renamed {current_db_name} to {archive_name}")
            
            # Create new database with same schema
            new_conn = sqlite3.connect(current_db_path)
            new_cursor = new_conn.cursor()
            
            for table_name, create_sql in tables_schema:
                new_cursor.execute(create_sql)
            
            new_conn.commit()
            new_conn.close()
            
            print(f"✅ Created fresh {current_db_name} with same schema")
            
            return True, f'Successfully archived to {archive_name} and created fresh {current_db_name}!'
            
        except Exception as e:
            print(f"❌ New Month failed: {e}")
            return False, f'Error creating new month: {str(e)}'
