import sqlite3
import os
from datetime import datetime

# Ruta absoluta a database/tasks.db
DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")

def connect():
    """Establece conexión con la base de datos"""
    return sqlite3.connect(DB_PATH)

def create_tables():
    """Crea las tablas necesarias si no existen"""
    conn = connect()
    cursor = conn.cursor()

    # Tabla principal de tareas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT,
            tags TEXT,
            priority INTEGER DEFAULT 1,
            due_date TEXT,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def init_db():
    """Inicializa la base de datos"""
    create_tables()
    print("Base de datos inicializada correctamente")