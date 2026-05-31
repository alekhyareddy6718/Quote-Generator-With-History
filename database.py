import sqlite3
import os
from datetime import datetime

DATABASE_NAME = "quotes.db"

def get_db_connection(db_path=DATABASE_NAME):
    """
    Establishes and returns a connection to the SQLite database.
    Configures the connection to return rows as dictionary-like objects.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=DATABASE_NAME):
    """
    Initializes the database. Creates the quotes table if it does not already exist.
    """
    query = """
    CREATE TABLE IF NOT EXISTS quotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote TEXT NOT NULL,
        author TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Database initialization error: {e}")
        raise e
    finally:
        if conn:
            conn.close()

def insert_quote(quote, author, db_path=DATABASE_NAME):
    """
    Inserts a newly generated quote into the database.
    Returns the newly inserted quote as a dictionary with its ID and timestamp.
    """
    query = "INSERT INTO quotes (quote, author) VALUES (?, ?)"
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query, (quote.strip(), author.strip()))
        conn.commit()
        inserted_id = cursor.lastrowid
        
        # Retrieve the inserted record to get the default timestamp
        cursor.execute("SELECT id, quote, author, created_at FROM quotes WHERE id = ?", (inserted_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    except sqlite3.Error as e:
        print(f"Database insert error: {e}")
        raise e
    finally:
        if conn:
            conn.close()

def get_history(page=1, per_page=10, search_query=None, search_by='all', db_path=DATABASE_NAME):
    """
    Retrieves a paginated list of generated quotes, ordered by latest first.
    Optionally filters quotes by a search query (either by quote, author, or both).
    """
    offset = (page - 1) * per_page
    
    # Build query dynamically based on search parameters
    query = "SELECT id, quote, author, created_at FROM quotes"
    params = []
    
    if search_query:
        search_term = f"%{search_query.strip()}%"
        if search_by == 'author':
            query += " WHERE author LIKE ?"
            params.append(search_term)
        elif search_by == 'quote':
            query += " WHERE quote LIKE ?"
            params.append(search_term)
        else:  # 'all'
            query += " WHERE quote LIKE ? OR author LIKE ?"
            params.extend([search_term, search_term])
            
    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([per_page, offset])
    
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        print(f"Database fetch error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def get_total_count(search_query=None, search_by='all', db_path=DATABASE_NAME):
    """
    Returns the total count of quotes stored in the database, with optional search filtering.
    Used for calculating pagination totals.
    """
    query = "SELECT COUNT(*) as total FROM quotes"
    params = []
    
    if search_query:
        search_term = f"%{search_query.strip()}%"
        if search_by == 'author':
            query += " WHERE author LIKE ?"
            params.append(search_term)
        elif search_by == 'quote':
            query += " WHERE quote LIKE ?"
            params.append(search_term)
        else:  # 'all'
            query += " WHERE quote LIKE ? OR author LIKE ?"
            params.extend([search_term, search_term])
            
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return row['total'] if row else 0
    except sqlite3.Error as e:
        print(f"Database count error: {e}")
        return 0
    finally:
        if conn:
            conn.close()

def get_statistics(db_path=DATABASE_NAME):
    """
    Calculates and returns statistics for the dashboard:
    - Total quotes generated
    - Unique authors count
    - Most frequent author
    - Quotes generated today
    """
    stats = {
        'total_quotes': 0,
        'unique_authors': 0,
        'most_frequent_author': 'N/A',
        'quotes_today': 0
    }
    
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        
        # 1. Total quotes
        cursor.execute("SELECT COUNT(*) as total FROM quotes")
        row = cursor.fetchone()
        if row:
            stats['total_quotes'] = row['total']
            
        # 2. Unique authors
        cursor.execute("SELECT COUNT(DISTINCT author) as unique_cnt FROM quotes")
        row = cursor.fetchone()
        if row:
            stats['unique_authors'] = row['unique_cnt']
            
        # 3. Most frequent author
        cursor.execute("""
            SELECT author, COUNT(*) as cnt 
            FROM quotes 
            GROUP BY author 
            ORDER BY cnt DESC, author ASC 
            LIMIT 1
        """)
        row = cursor.fetchone()
        if row:
            stats['most_frequent_author'] = f"{row['author']} ({row['cnt']})"
            
        # 4. Quotes generated today (local date)
        cursor.execute("SELECT COUNT(*) as today_cnt FROM quotes WHERE date(created_at, 'localtime') = date('now', 'localtime')")
        row = cursor.fetchone()
        if row:
            stats['quotes_today'] = row['today_cnt']
            
    except sqlite3.Error as e:
        print(f"Database stats computation error: {e}")
    finally:
        if conn:
            conn.close()
            
    return stats

def delete_quote(quote_id, db_path=DATABASE_NAME):
    """
    Deletes a specific quote by its primary key ID.
    Returns True if a row was affected, False otherwise.
    """
    query = "DELETE FROM quotes WHERE id = ?"
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query, (quote_id,))
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Database delete error: {e}")
        return False
    finally:
        if conn:
            conn.close()

def delete_all_quotes(db_path=DATABASE_NAME):
    """
    Deletes all records from the quotes table.
    Returns True on success, False on error.
    """
    query = "DELETE FROM quotes"
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Database delete all error: {e}")
        return False
    finally:
        if conn:
            conn.close()

def get_all_quotes(db_path=DATABASE_NAME):
    """
    Fetches all quotes in the database, ordered latest first, without pagination limits.
    Mainly used for the CSV exporter.
    """
    query = "SELECT id, quote, author, created_at FROM quotes ORDER BY id DESC"
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        print(f"Database fetch all error: {e}")
        return []
    finally:
        if conn:
            conn.close()
