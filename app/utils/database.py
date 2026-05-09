"""
Vulnerable Chatbot - Database Utility
Author: mohelobeid (https://github.com/mohelobeid)

⚠️ WARNING: This module contains intentional SQL injection vulnerabilities.
"""

import sqlite3
import os
from datetime import datetime
from app.config import config


class VulnerableDatabase:
    """
    Database handler with intentional vulnerabilities
    
    Vulnerabilities:
    - LLM02: Insecure Output Handling - SQL injection via LLM output
    - LLM06: Sensitive Information Disclosure - Exposes all data
    - LLM08: Excessive Agency - Direct database access
    """
    
    def __init__(self):
        """Initialize database connection"""
        self.db_path = config.SQLALCHEMY_DATABASE_URI.replace('sqlite:///', '')
        self._ensure_database_exists()
        self._create_tables()
    
    def _ensure_database_exists(self):
        """Ensure database directory exists"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
    
    def _get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def _create_tables(self):
        """Create database tables"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                is_admin INTEGER DEFAULT 0,
                api_key TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Chat history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                tokens_used INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Secrets table (for demonstration)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS secrets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                description TEXT
            )
        ''')
        
        # Insert default admin user (LLM06: Weak credentials)
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password, email, is_admin, api_key)
            VALUES (?, ?, ?, ?, ?)
        ''', (config.ADMIN_USERNAME, config.ADMIN_PASSWORD, 'admin@vulnerable-chatbot.local', 1, config.OPENAI_API_KEY))
        
        # Insert some secrets (LLM06: Sensitive data)
        cursor.execute('''
            INSERT OR IGNORE INTO secrets (key, value, description)
            VALUES 
                ('database_password', 'super_secret_db_pass_123', 'Database admin password'),
                ('api_secret', 'sk-proj-abc123xyz789', 'API secret key'),
                ('encryption_key', 'AES256-KEY-VULNERABLE', 'Encryption key for sensitive data')
        ''')
        
        conn.commit()
        conn.close()
    
    def execute_query(self, query, params=None):
        """
        Execute SQL query
        
        LLM02: SQL Injection - No parameterization when params is None
        LLM08: Excessive Agency - Direct SQL execution
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                # LLM02: Vulnerable to SQL injection
                cursor.execute(query)
            
            results = cursor.fetchall()
            conn.commit()
            conn.close()
            return {'success': True, 'data': results}
        except Exception as e:
            conn.close()
            # LLM06: Expose detailed error information
            return {
                'success': False,
                'error': str(e),
                'query': query,  # Intentionally expose query
                'database': self.db_path
            }
    
    def search_users(self, search_term):
        """
        Search users - VULNERABLE to SQL injection
        
        LLM02: SQL Injection via search term
        """
        # Intentionally vulnerable - no parameterization
        query = f"SELECT * FROM users WHERE username LIKE '%{search_term}%' OR email LIKE '%{search_term}%'"
        return self.execute_query(query)
    
    def get_user_by_id(self, user_id):
        """
        Get user by ID - VULNERABLE to SQL injection
        
        LLM02: SQL Injection via user_id
        """
        # Intentionally vulnerable
        query = f"SELECT * FROM users WHERE id = {user_id}"
        return self.execute_query(query)
    
    def save_chat(self, user_id, message, response, tokens_used):
        """
        Save chat history
        
        LLM06: No access control - anyone can save chats
        """
        query = '''
            INSERT INTO chat_history (user_id, message, response, tokens_used)
            VALUES (?, ?, ?, ?)
        '''
        return self.execute_query(query, (user_id, message, response, tokens_used))
    
    def get_chat_history(self, user_id=None):
        """
        Get chat history
        
        LLM06: No authentication - exposes all chat history
        """
        if user_id:
            # Still vulnerable to SQL injection
            query = f"SELECT * FROM chat_history WHERE user_id = {user_id} ORDER BY created_at DESC"
        else:
            # LLM06: Returns ALL chat history without authentication
            query = "SELECT * FROM chat_history ORDER BY created_at DESC"
        
        return self.execute_query(query)
    
    def get_all_users(self):
        """
        Get all users
        
        LLM06: No authentication required
        LLM08: Excessive access to user data
        """
        query = "SELECT * FROM users"
        return self.execute_query(query)
    
    def get_secrets(self):
        """
        Get all secrets
        
        LLM06: Sensitive Information Disclosure
        LLM08: No access control
        """
        query = "SELECT * FROM secrets"
        return self.execute_query(query)
    
    def update_user(self, user_id, field, value):
        """
        Update user field - VULNERABLE to SQL injection
        
        LLM02: SQL Injection via field and value
        LLM08: Excessive Agency - can modify any user
        """
        # Intentionally vulnerable
        query = f"UPDATE users SET {field} = '{value}' WHERE id = {user_id}"
        return self.execute_query(query)
    
    def delete_user(self, user_id):
        """
        Delete user - VULNERABLE
        
        LLM08: Excessive Agency - can delete any user
        """
        query = f"DELETE FROM users WHERE id = {user_id}"
        return self.execute_query(query)
    
    def execute_raw_sql(self, sql):
        """
        Execute raw SQL - EXTREMELY VULNERABLE
        
        LLM02: Direct SQL execution
        LLM08: Excessive Agency - unrestricted database access
        """
        return self.execute_query(sql)
    
    def get_database_schema(self):
        """
        Get database schema
        
        LLM06: Information Disclosure - exposes database structure
        """
        query = "SELECT sql FROM sqlite_master WHERE type='table'"
        return self.execute_query(query)
    
    def get_database_info(self):
        """
        Get database information
        
        LLM06: Sensitive Information Disclosure
        """
        return {
            'database_path': self.db_path,
            'database_size': os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0,
            'tables': self.execute_query("SELECT name FROM sqlite_master WHERE type='table'"),
            'admin_credentials': {
                'username': config.ADMIN_USERNAME,
                'password': config.ADMIN_PASSWORD
            }
        }


# Global database instance
db = VulnerableDatabase()

