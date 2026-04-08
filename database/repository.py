from database.db import connect
from models.task import Task
from datetime import datetime


class TaskRepository:
    """Repositorio para gestionar operaciones CRUD de tareas"""

    @staticmethod
    def create(task):
        """Crea una nueva tarea en la base de datos"""
        conn = connect()
        cursor = conn.cursor()

        cursor.execute("""
                       INSERT INTO tasks (title, description, category, tags, priority,
                                          due_date, completed, created_at, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                       """, (task.title, task.description, task.category, task.tags,
                             task.priority, task.due_date, task.completed,
                             task.created_at, task.updated_at))

        task.id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task

    @staticmethod
    def get_all():
        """Obtiene todas las tareas"""
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()

        tasks = []
        for row in rows:
            task = Task(
                title=row[1],
                description=row[2],
                category=row[3],
                tags=row[4],
                priority=row[5],
                due_date=row[6],
                completed=row[7],
                created_at=row[8],
                updated_at=row[9],
                task_id=row[0]
            )
            tasks.append(task)
        return tasks

    @staticmethod
    def get_by_id(task_id):
        """Obtiene una tarea por su ID"""
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return Task(
                title=row[1],
                description=row[2],
                category=row[3],
                tags=row[4],
                priority=row[5],
                due_date=row[6],
                completed=row[7],
                created_at=row[8],
                updated_at=row[9],
                task_id=row[0]
            )
        return None

    @staticmethod
    def update(task):
        """Actualiza una tarea existente"""
        conn = connect()
        cursor = conn.cursor()

        task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
                       UPDATE tasks
                       SET title       = ?,
                           description = ?,
                           category    = ?,
                           tags        = ?,
                           priority    = ?,
                           due_date    = ?,
                           completed   = ?,
                           updated_at  = ?
                       WHERE id = ?
                       """, (task.title, task.description, task.category, task.tags,
                             task.priority, task.due_date, task.completed,
                             task.updated_at, task.id))

        conn.commit()
        conn.close()

    @staticmethod
    def delete(task_id):
        """Elimina una tarea"""
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def toggle_completed(task_id):
        """Marca/desmarca una tarea como completada"""
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT completed FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()

        if row:
            new_status = 1 if row[0] == 0 else 0
            cursor.execute("UPDATE tasks SET completed = ?, updated_at = ? WHERE id = ?",
                           (new_status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), task_id))
            conn.commit()

        conn.close()

    @staticmethod
    def filter_tasks(category=None, priority=None, completed=None):
        """Filtra tareas por categoría, prioridad o estado"""
        conn = connect()
        cursor = conn.cursor()

        query = "SELECT * FROM tasks WHERE 1=1"
        params = []

        if category:
            query += " AND category = ?"
            params.append(category)

        if priority is not None:
            query += " AND priority = ?"
            params.append(priority)

        if completed is not None:
            query += " AND completed = ?"
            params.append(completed)

        query += " ORDER BY created_at DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        tasks = []
        for row in rows:
            task = Task(
                title=row[1],
                description=row[2],
                category=row[3],
                tags=row[4],
                priority=row[5],
                due_date=row[6],
                completed=row[7],
                created_at=row[8],
                updated_at=row[9],
                task_id=row[0]
            )
            tasks.append(task)
        return tasks

    @staticmethod
    def get_statistics():
        """Obtiene estadísticas de las tareas"""
        conn = connect()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM tasks")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM tasks WHERE completed = 1")
        completed = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM tasks WHERE completed = 0")
        pending = cursor.fetchone()[0]

        conn.close()

        percentage = (completed / total * 100) if total > 0 else 0

        return {
            'total': total,
            'completed': completed,
            'pending': pending,
            'percentage': round(percentage, 2)
        }