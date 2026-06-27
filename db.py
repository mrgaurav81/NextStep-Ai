import sqlite3
from typing import List, Dict, Any, Optional

DB_NAME = 'nextstep_ai.db'

# Helper function to connect to the database
def get_connection():
    return sqlite3.connect(DB_NAME)

# Initialize database with tables for students and recommendations
def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        class_year TEXT,
        interests TEXT,
        goals TEXT,
        time_availability INTEGER
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS recommendations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        roadmap TEXT,
        recommendation_type TEXT DEFAULT 'rule-based',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(student_id) REFERENCES students(id)
    )''')
    # New tables for ML and user feedback
    c.execute('''CREATE TABLE IF NOT EXISTS module_ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        module_name TEXT,
        rating INTEGER CHECK(rating >= 1 AND rating <= 5),
        completed INTEGER DEFAULT 0,
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(student_id) REFERENCES students(id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS student_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        module_name TEXT,
        status TEXT DEFAULT 'not-started',
        hours_spent INTEGER DEFAULT 0,
        started_at TIMESTAMP,
        completed_at TIMESTAMP,
        FOREIGN KEY(student_id) REFERENCES students(id)
    )''')
    conn.commit()
    conn.close()

# Insert a new student profile
def insert_student(profile: Dict[str, Any]) -> int:
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO students (name, class_year, interests, goals, time_availability)
                 VALUES (?, ?, ?, ?, ?)''',
              (profile['name'], profile['class_year'], profile['interests'], profile['goals'], profile['time_availability']))
    student_id = c.lastrowid
    conn.commit()
    conn.close()
    return student_id

# Fetch a student profile by id
def fetch_student(student_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM students WHERE id = ?', (student_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {
            'id': row[0],
            'name': row[1],
            'class_year': row[2],
            'interests': row[3],
            'goals': row[4],
            'time_availability': row[5]
        }
    return None

# Save a recommendation for a student
def save_recommendation(student_id: int, roadmap: str, recommendation_type: str = 'rule-based'):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO recommendations (student_id, roadmap, recommendation_type) VALUES (?, ?, ?)''',
              (student_id, roadmap, recommendation_type))
    conn.commit()
    conn.close()

# Fetch recommendations for a student
def fetch_recommendations(student_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM recommendations WHERE student_id = ?', (student_id,))
    rows = c.fetchall()
    conn.close()
    return [
        {'id': row[0], 'student_id': row[1], 'roadmap': row[2], 'created_at': row[3]}
        for row in rows
    ]

# Add module rating by student
def add_module_rating(student_id: int, module_name: str, rating: int, completed: bool = False, feedback: str = ''):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO module_ratings (student_id, module_name, rating, completed, feedback)
                 VALUES (?, ?, ?, ?, ?)''',
              (student_id, module_name, rating, 1 if completed else 0, feedback))
    conn.commit()
    conn.close()

# Update student progress for a module
def update_progress(student_id: int, module_name: str, status: str, hours_spent: int = 0):
    conn = get_connection()
    c = conn.cursor()
    # Check if progress entry exists
    c.execute('SELECT id FROM student_progress WHERE student_id = ? AND module_name = ?',
              (student_id, module_name))
    existing = c.fetchone()
    
    if existing:
        # Update existing progress
        c.execute('''UPDATE student_progress 
                     SET status = ?, hours_spent = ?,
                     completed_at = CASE WHEN ? = 'completed' THEN CURRENT_TIMESTAMP ELSE completed_at END
                     WHERE student_id = ? AND module_name = ?''',
                  (status, hours_spent, status, student_id, module_name))
    else:
        # Insert new progress
        c.execute('''INSERT INTO student_progress (student_id, module_name, status, hours_spent, started_at)
                     VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)''',
                  (student_id, module_name, status, hours_spent))
    conn.commit()
    conn.close()

# Get all module ratings
def get_all_ratings() -> List[Dict[str, Any]]:
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM module_ratings')
    rows = c.fetchall()
    conn.close()
    return [
        {
            'id': row[0],
            'student_id': row[1],
            'module_name': row[2],
            'rating': row[3],
            'completed': row[4],
            'feedback': row[5],
            'created_at': row[6]
        }
        for row in rows
    ]

# Get student progress
def get_student_progress(student_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM student_progress WHERE student_id = ?', (student_id,))
    rows = c.fetchall()
    conn.close()
    return [
        {
            'id': row[0],
            'student_id': row[1],
            'module_name': row[2],
            'status': row[3],
            'hours_spent': row[4],
            'started_at': row[5],
            'completed_at': row[6]
        }
        for row in rows
    ]

# Call this at the start of your app to ensure DB is ready
init_db()
