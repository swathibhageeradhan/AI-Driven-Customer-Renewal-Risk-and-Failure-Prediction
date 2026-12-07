import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'users.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create prediction history table to store past predictions if desired
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            customer_name TEXT,
            contract_type TEXT,
            contract_value REAL,
            satisfaction_score REAL,
            prediction INTEGER,
            failure_prob REAL,
            success_prob REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Pre-seed demo user if not present (admin / admin123)
    cursor.execute('SELECT id FROM users WHERE username = ?', ('admin',))
    if not cursor.fetchone():
        demo_hash = generate_password_hash('admin123')
        cursor.execute(
            'INSERT INTO users (fullname, email, username, password_hash) VALUES (?, ?, ?, ?)',
            ('System Administrator', 'admin@renewalrisk.ai', 'admin', demo_hash)
        )
        
    conn.commit()
    conn.close()

def register_user(fullname, email, username, password):
    conn = get_db()
    cursor = conn.cursor()
    try:
        pw_hash = generate_password_hash(password)
        cursor.execute(
            'INSERT INTO users (fullname, email, username, password_hash) VALUES (?, ?, ?, ?)',
            (fullname.strip(), email.strip().lower(), username.strip(), pw_hash)
        )
        conn.commit()
        return True, "Registration successful! You can now log in."
    except sqlite3.IntegrityError as e:
        error_msg = str(e).lower()
        if 'email' in error_msg:
            return False, "An account with this email address already exists."
        elif 'username' in error_msg:
            return False, "This username is already taken. Please choose another."
        else:
            return False, "Registration failed due to a database constraint error."
    except Exception as e:
        return False, f"Error during registration: {str(e)}"
    finally:
        conn.close()

def verify_user(username, password):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ? OR email = ?', (username.strip(), username.strip().lower()))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        return dict(user)
    return None

def save_prediction(username, customer_name, contract_type, contract_value, satisfaction_score, prediction, failure_prob, success_prob):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions (username, customer_name, contract_type, contract_value, satisfaction_score, prediction, failure_prob, success_prob)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (username, customer_name, contract_type, contract_value, satisfaction_score, prediction, failure_prob, success_prob))
    conn.commit()
    conn.close()

def get_recent_predictions(limit=5):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM predictions ORDER BY id DESC LIMIT ?', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
