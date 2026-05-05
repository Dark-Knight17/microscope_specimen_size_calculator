import sqlite3
import os
from typing import List, Dict, Any, Optional

# Path to the database file
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'database', 'microscope.db'))

def get_connection():
    """Returns a connection to the SQLite database."""
    # Ensure the database directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    """Initializes the database schema."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            image_path TEXT,
            measured_size REAL NOT NULL,
            microscope_type TEXT NOT NULL,
            magnification_factor INTEGER NOT NULL,
            real_size REAL NOT NULL,
            output_unit TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_calculation(data: Dict[str, Any]) -> int:
    """
    Saves a calculation record to the database.
    Returns the ID of the new record.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO calculations (
            username, image_path, measured_size, microscope_type, 
            magnification_factor, real_size, output_unit
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['username'],
        data.get('image_path'),
        data['measured_size'],
        data['microscope_type'],
        data['magnification_factor'],
        data['real_size'],
        data['output_unit']
    ))
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return record_id

def get_all_calculations(username: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Retrieves calculation history. Optionally filtered by username.
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if username:
        cursor.execute('SELECT * FROM calculations WHERE username = ? ORDER BY timestamp DESC', (username,))
    else:
        cursor.execute('SELECT * FROM calculations ORDER BY timestamp DESC')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def delete_calculation(calc_id: int) -> bool:
    """
    Deletes a calculation record by ID.
    Returns True if a record was deleted.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM calculations WHERE id = ?', (calc_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def search_calculations(query: str) -> List[Dict[str, Any]]:
    """
    Searches calculations by username or microscope type.
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    search_term = f"%{query}%"
    cursor.execute('''
        SELECT * FROM calculations 
        WHERE username LIKE ? OR microscope_type LIKE ?
        ORDER BY timestamp DESC
    ''', (search_term, search_term))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

# Initialize database on module load
if __name__ == "__main__":
    init_db()
    print(f"Database initialized at: {DB_PATH}")
else:
    # Ensure DB is initialized when imported
    init_db()
