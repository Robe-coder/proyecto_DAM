from datetime import datetime


class Task:
    """Modelo que representa una tarea"""

    def __init__(self, title, description="", category="", tags="",
                 priority=1, due_date=None, completed=0, task_id=None,
                 created_at=None, updated_at=None):
        self.id = task_id
        self.title = title
        self.description = description
        self.category = category
        self.tags = tags  # Formato: "tag1,tag2,tag3"
        self.priority = priority  # 1=Baja, 2=Media, 3=Alta
        self.due_date = due_date  # Formato: "YYYY-MM-DD"
        self.completed = completed  # 0=No, 1=Sí
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.updated_at = updated_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        """Convierte la tarea a diccionario"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'tags': self.tags,
            'priority': self.priority,
            'due_date': self.due_date,
            'completed': self.completed,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

    def get_tags_list(self):
        """Devuelve las etiquetas como lista"""
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(',')]

    def __str__(self):
        status = "✅" if self.completed else "❌"
        return f"{status} [{self.priority}] {self.title}"