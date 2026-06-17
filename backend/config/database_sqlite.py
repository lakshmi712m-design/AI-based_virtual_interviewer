import sqlite3
import os
import json
from contextlib import contextmanager

DATABASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'interview_tool.db'))

def init_db():
    """Initialize SQLite database"""
    try:
        # Create database file if it doesn't exist
        conn = sqlite3.connect(DATABASE_PATH)
        conn.close()
        print("✓ Database connection successful")
        create_tables()
    except Exception as e:
        print(f"✗ Database connection failed: {e}")

@contextmanager
def get_db_connection():
    """Get database connection context manager"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Enable dict-like access
    try:
        yield conn
    finally:
        conn.close()

def execute_query(query, params=None, fetch=False):
    """Execute a database query"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchall()
                # Convert Row objects to dictionaries
                return [dict(row) for row in result]
            else:
                conn.commit()
                return True
                
    except Exception as e:
        raise e

def create_tables():
    """Create database tables if they don't exist"""
    tables = [
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            first_name TEXT,
            last_name TEXT,
            phone TEXT,
            date_of_birth DATE,
            profile_picture TEXT,
            bio TEXT,
            current_position TEXT,
            experience_level TEXT DEFAULT 'entry',
            preferred_interview_duration INTEGER DEFAULT 5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name TEXT UNIQUE NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_id INTEGER,
            difficulty TEXT CHECK(difficulty IN ('easy','intermediate','advanced')) NOT NULL,
            question TEXT NOT NULL,
            answer TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS user_resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            extracted_text TEXT,
            skills TEXT,  -- JSON string
            experience_years INTEGER,
            suggested_roles TEXT,  -- JSON string
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS interview_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            role_id INTEGER,
            duration_minutes INTEGER DEFAULT 5,
            duration_seconds INTEGER,
            questions_asked TEXT,  -- JSON string
            questions_answered INTEGER,
            overall_score REAL,
            technical_score REAL,
            behavioral_score REAL,
            communication_score REAL,
            content_accuracy_score REAL,
            overall_rating TEXT,
            analysis_type TEXT,
            performance_data TEXT,  -- JSON string
            session_id TEXT UNIQUE,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
        )
        """
    ]
    
    for table_sql in tables:
        try:
            execute_query(table_sql)
            print(f"✓ Table created/verified")
        except Exception as e:
            print(f"✗ Error creating table: {e}")