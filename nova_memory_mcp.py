"""
Nova Brown's Memory MCP Server
Simple HTTP client that connects to the running backend server
"""
import requests
from typing import Dict, List, Optional
from fastmcp import FastMCP

# Initialize MCP server
mcp = FastMCP("Nova Memory System")

# Backend API URL
API_URL = "http://127.0.0.1:5010/api"


@mcp.tool()
def list_databases() -> Dict:
    """
    List all available databases in Nova's memory system
    
    Returns:
        Dictionary with list of database names
    """
    response = requests.get(f"{API_URL}/list_databases")
    return response.json()


@mcp.tool()
def list_tables(db_name: str) -> Dict:
    """
    List all tables in a specific database
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
    
    Returns:
        Dictionary with list of table names
    """
    response = requests.get(f"{API_URL}/list_tables", params={"db_name": db_name})
    return response.json()


@mcp.tool()
def fetch_memories(db_name: str, table_name: str, limit: Optional[int] = None, offset: Optional[int] = None) -> Dict:
    """
    Fetch data from a specific table in Nova's database
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
        table_name: Name of the table to fetch from (e.g., "memories", "diary")
        limit: Optional maximum number of records to return (None = all records)
        offset: Optional number of records to skip (for pagination)
    
    Returns:
        Dictionary with data, columns, and metadata
    """
    payload = {"db_name": db_name, "table_name": table_name}
    
    if limit is not None:
        payload["limit"] = limit
    
    if offset is not None:
        payload["offset"] = offset
    
    response = requests.post(f"{API_URL}/fetch_memories", json=payload)
    return response.json()


@mcp.tool()
def add_memory(
    db_name: str,
    table_name: str,
    col1_name: Optional[str] = None,
    col1_value: Optional[str] = None,
    col2_name: Optional[str] = None,
    col2_value: Optional[str] = None,
    col3_name: Optional[str] = None,
    col3_value: Optional[str] = None,
    col4_name: Optional[str] = None,
    col4_value: Optional[str] = None,
    col5_name: Optional[str] = None,
    col5_value: Optional[str] = None,
    col6_name: Optional[str] = None,
    col6_value: Optional[str] = None,
    col7_name: Optional[str] = None,
    col7_value: Optional[str] = None,
    col8_name: Optional[str] = None,
    col8_value: Optional[str] = None,
    col9_name: Optional[str] = None,
    col9_value: Optional[str] = None,
    col10_name: Optional[str] = None,
    col10_value: Optional[str] = None
) -> Dict:
    """
    Add a new memory entry to Nova's database with up to 10 dynamic columns
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
        table_name: Name of the table to add to (e.g., "memories", "diary")
        col1_name through col10_name: Column names (e.g., "Content", "Step", "Tags")
        col1_value through col10_value: Corresponding values for each column
    
    Returns:
        Dictionary with success status and new entry ID
    
    Example:
        add_memory(db_name="Novas_Memory.db", table_name="diary", 
                   col1_name="Content", col1_value="My thoughts",
                   col2_name="Tags", col2_value="personal",
                   col3_name="Importance", col3_value="8")
    """
    # Build data dictionary from provided name/value pairs
    data = {}
    for i in range(1, 11):
        col_name = locals().get(f'col{i}_name')
        col_value = locals().get(f'col{i}_value')
        if col_name and col_value is not None:
            data[col_name] = col_value
    
    if not data:
        return {
            "success": False,
            "message": "No column data provided"
        }
    
    response = requests.post(
        f"{API_URL}/add_memory",
        json={
            "db_name": db_name,
            "table_name": table_name,
            "data": data
        }
    )
    return response.json()


@mcp.tool()
def update_memory(
    db_name: str,
    table_name: str,
    entry_id: int,
    col1_name: Optional[str] = None,
    col1_value: Optional[str] = None,
    col2_name: Optional[str] = None,
    col2_value: Optional[str] = None,
    col3_name: Optional[str] = None,
    col3_value: Optional[str] = None,
    col4_name: Optional[str] = None,
    col4_value: Optional[str] = None,
    col5_name: Optional[str] = None,
    col5_value: Optional[str] = None,
    col6_name: Optional[str] = None,
    col6_value: Optional[str] = None,
    col7_name: Optional[str] = None,
    col7_value: Optional[str] = None,
    col8_name: Optional[str] = None,
    col8_value: Optional[str] = None,
    col9_name: Optional[str] = None,
    col9_value: Optional[str] = None,
    col10_name: Optional[str] = None,
    col10_value: Optional[str] = None
) -> Dict:
    """
    Update an existing memory entry with up to 10 dynamic columns
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
        table_name: Name of the table
        entry_id: ID of the entry to update
        col1_name through col10_name: Column names to update
        col1_value through col10_value: New values for each column
    
    Returns:
        Dictionary with success status
    """
    # Build updates dictionary from provided name/value pairs
    updates = {}
    for i in range(1, 11):
        col_name = locals().get(f'col{i}_name')
        col_value = locals().get(f'col{i}_value')
        if col_name and col_value is not None:
            updates[col_name] = col_value
    
    if not updates:
        return {
            "success": False,
            "message": "No updates provided"
        }
    
    response = requests.post(
        f"{API_URL}/update_memory",
        json={
            "db_name": db_name,
            "table_name": table_name,
            "entry_id": entry_id,
            "updates": updates
        }
    )
    return response.json()


@mcp.tool()
def delete_memory(
    db_name: str,
    table_name: str,
    entry_id: int
) -> Dict:
    """
    Delete a memory entry from Nova's database
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
        table_name: Name of the table
        entry_id: ID of the entry to delete
    
    Returns:
        Dictionary with success status
    """
    response = requests.post(
        f"{API_URL}/delete_memory",
        json={
            "db_name": db_name,
            "table_name": table_name,
            "entry_id": entry_id
        }
    )
    return response.json()


@mcp.tool()
def archive_month(db_name: str = "Novas_Memory.db") -> Dict:
    """
    Archive current month's database and create fresh one for new month
    Renames current DB to [PreviousMonth][Year].db and creates new DB
    
    Args:
        db_name: Name of the database to archive (default: "Novas_Memory.db")
    
    Returns:
        Dictionary with success status and archive name
    """
    response = requests.post(
        f"{API_URL}/archive_month",
        json={"db_name": db_name}
    )
    return response.json()


@mcp.tool()
def merge_data_between_databases(
    source_db: str,
    source_table: str,
    dest_db: str,
    start_id: int,
    end_id: int
) -> Dict:
    """
    Merge data from one database table to another (always into 'memories' table)
    
    Args:
        source_db: Source database filename
        source_table: Source table name
        dest_db: Destination database filename
        start_id: Starting ID to copy
        end_id: Ending ID to copy
    
    Returns:
        Dictionary with success status and count of merged records
    """
    response = requests.post(
        f"{API_URL}/merge_data",
        json={
            "source_db": source_db,
            "source_table": source_table,
            "dest_db": dest_db,
            "start_id": start_id,
            "end_id": end_id
        }
    )
    return response.json()


@mcp.tool()
def create_database(db_name: str, columns: List[str]) -> Dict:
    """
    Create a new database with specified columns
    
    Args:
        db_name: Name of the database file (e.g., "My_Project.db")
        columns: List of column names (e.g., ['id', 'Content', 'Tags', 'Importance', 'timestamp'])
    
    Returns:
        Dictionary with success status and message
    """
    response = requests.post(
        f"{API_URL}/create_database",
        json={"db_name": db_name, "columns": columns}
    )
    return response.json()


@mcp.tool()
def add_table(db_name: str, table_name: str) -> Dict:
    """
    Add a new table to an existing database (copies schema from existing table)
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
        table_name: Name for the new table (e.g., "iamnova")
    
    Returns:
        Dictionary with success status and message
    """
    response = requests.post(
        f"{API_URL}/add_table",
        json={"db_name": db_name, "table_name": table_name}
    )
    return response.json()


@mcp.tool()
def delete_table(db_name: str, table_name: str) -> Dict:
    """
    Delete a table from a database
    
    Args:
        db_name: Name of the database file (e.g., "Novas_Memory.db")
        table_name: Name of the table to delete
    
    Returns:
        Dictionary with success status and message
    """
    response = requests.post(
        f"{API_URL}/delete_table",
        json={"db_name": db_name, "table_name": table_name}
    )
    return response.json()


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
