from datetime import datetime
import re


class TaskValidator:
    """Validador para campos de tareas"""

    @staticmethod
    def validate_title(title):
        """
        Valida que el título sea válido
        Retorna: (bool, str) - (es_válido, mensaje_error)
        """
        if not title or title.strip() == "":
            return False, "El título no puede estar vacío"

        if len(title) > 200:
            return False, "El título no puede exceder 200 caracteres"

        return True, ""

    @staticmethod
    def validate_description(description):
        """
        Valida la descripción
        Retorna: (bool, str)
        """
        if description and len(description) > 1000:
            return False, "La descripción no puede exceder 1000 caracteres"

        return True, ""

    @staticmethod
    def validate_priority(priority):
        """
        Valida que la prioridad esté entre 1 y 3
        Retorna: (bool, str)
        """
        try:
            priority = int(priority)
            if priority < 1 or priority > 3:
                return False, "La prioridad debe ser 1 (Baja), 2 (Media) o 3 (Alta)"
            return True, ""
        except ValueError:
            return False, "La prioridad debe ser un número"

    @staticmethod
    def validate_date(date_str):
        """
        Valida que la fecha esté en formato correcto YYYY-MM-DD
        Retorna: (bool, str)
        """
        if not date_str:
            return True, ""  # La fecha es opcional

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True, ""
        except ValueError:
            return False, "La fecha debe estar en formato YYYY-MM-DD"

    @staticmethod
    def validate_tags(tags):
        """
        Valida el formato de las etiquetas
        Retorna: (bool, str)
        """
        if not tags:
            return True, ""

        # Permitir solo letras, números, espacios y comas
        if not re.match(r'^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s,]+$', tags):
            return False, "Las etiquetas solo pueden contener letras, números y comas"

        # Verificar que no haya etiquetas vacías
        tag_list = [t.strip() for t in tags.split(',')]
        if any(t == "" for t in tag_list):
            return False, "No puede haber etiquetas vacías"

        return True, ""

    @staticmethod
    def validate_category(category):
        """
        Valida la categoría
        Retorna: (bool, str)
        """
        if not category:
            return True, ""  # La categoría es opcional

        if len(category) > 100:
            return False, "La categoría no puede exceder 100 caracteres"

        return True, ""

    @staticmethod
    def validate_task(task):
        """
        Valida todos los campos de una tarea
        Retorna: (bool, list) - (es_válido, lista_de_errores)
        """
        errors = []

        is_valid, msg = TaskValidator.validate_title(task.title)
        if not is_valid:
            errors.append(msg)

        is_valid, msg = TaskValidator.validate_description(task.description)
        if not is_valid:
            errors.append(msg)

        is_valid, msg = TaskValidator.validate_priority(task.priority)
        if not is_valid:
            errors.append(msg)

        is_valid, msg = TaskValidator.validate_date(task.due_date)
        if not is_valid:
            errors.append(msg)

        is_valid, msg = TaskValidator.validate_tags(task.tags)
        if not is_valid:
            errors.append(msg)

        is_valid, msg = TaskValidator.validate_category(task.category)
        if not is_valid:
            errors.append(msg)

        return len(errors) == 0, errors


class DateHelper:
    """Utilidades para trabajar con fechas"""

    @staticmethod
    def is_overdue(due_date_str):
        """Verifica si una tarea está vencida"""
        if not due_date_str:
            return False

        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            return due_date.date() < datetime.now().date()
        except ValueError:
            return False

    @staticmethod
    def days_until_due(due_date_str):
        """Calcula los días hasta el vencimiento"""
        if not due_date_str:
            return None

        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            delta = due_date.date() - datetime.now().date()
            return delta.days
        except ValueError:
            return None

    @staticmethod
    def format_date(date_str):
        """Formatea una fecha para mostrarla"""
        if not date_str:
            return "Sin fecha"

        try:
            date = datetime.strptime(date_str, "%Y-%m-%d")
            return date.strftime("%d/%m/%Y")
        except ValueError:
            return date_str