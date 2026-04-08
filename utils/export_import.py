import json
import csv
from database.repository import TaskRepository
from models.task import Task
from datetime import datetime


class DataExporter:
    """Clase para exportar datos"""

    @staticmethod
    def export_to_json(filepath):
        """
        Exporta todas las tareas a un archivo JSON
        Returns: (bool, str) - (éxito, mensaje)
        """
        try:
            tasks = TaskRepository.get_all()

            tasks_data = []
            for task in tasks:
                tasks_data.append(task.to_dict())

            export_data = {
                'export_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'total_tasks': len(tasks),
                'tasks': tasks_data
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=4, ensure_ascii=False)

            return True, f"Exportadas {len(tasks)} tareas a JSON"

        except Exception as e:
            return False, f"Error al exportar: {str(e)}"

    @staticmethod
    def export_to_csv(filepath):
        """
        Exporta todas las tareas a un archivo CSV
        Returns: (bool, str) - (éxito, mensaje)
        """
        try:
            tasks = TaskRepository.get_all()

            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['id', 'title', 'description', 'category', 'tags',
                              'priority', 'due_date', 'completed', 'created_at', 'updated_at']

                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for task in tasks:
                    writer.writerow(task.to_dict())

            return True, f"Exportadas {len(tasks)} tareas a CSV"

        except Exception as e:
            return False, f"Error al exportar: {str(e)}"


class DataImporter:
    """Clase para importar datos"""

    @staticmethod
    def import_from_json(filepath):
        """
        Importa tareas desde un archivo JSON
        Returns: (bool, str, int) - (éxito, mensaje, cantidad_importada)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if 'tasks' not in data:
                return False, "Archivo JSON inválido: no contiene 'tasks'", 0

            imported_count = 0
            errors = []

            for task_data in data['tasks']:
                try:
                    # Crear tarea sin ID (se autogenerará)
                    task = Task(
                        title=task_data.get('title', 'Sin título'),
                        description=task_data.get('description', ''),
                        category=task_data.get('category', ''),
                        tags=task_data.get('tags', ''),
                        priority=task_data.get('priority', 1),
                        due_date=task_data.get('due_date'),
                        completed=task_data.get('completed', 0)
                    )

                    TaskRepository.create(task)
                    imported_count += 1

                except Exception as e:
                    errors.append(f"Error en tarea '{task_data.get('title', 'desconocida')}': {str(e)}")

            if errors:
                error_msg = "\n".join(errors[:5])  # Mostrar máximo 5 errores
                return True, f"Importadas {imported_count} tareas con algunos errores:\n{error_msg}", imported_count

            return True, f"Importadas {imported_count} tareas correctamente", imported_count

        except FileNotFoundError:
            return False, "Archivo no encontrado", 0
        except json.JSONDecodeError:
            return False, "Archivo JSON inválido o corrupto", 0
        except Exception as e:
            return False, f"Error al importar: {str(e)}", 0

    @staticmethod
    def import_from_csv(filepath):
        """
        Importa tareas desde un archivo CSV
        Returns: (bool, str, int) - (éxito, mensaje, cantidad_importada)
        """
        try:
            imported_count = 0
            errors = []

            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for row in reader:
                    try:
                        task = Task(
                            title=row.get('title', 'Sin título'),
                            description=row.get('description', ''),
                            category=row.get('category', ''),
                            tags=row.get('tags', ''),
                            priority=int(row.get('priority', 1)),
                            due_date=row.get('due_date') if row.get('due_date') else None,
                            completed=int(row.get('completed', 0))
                        )

                        TaskRepository.create(task)
                        imported_count += 1

                    except Exception as e:
                        errors.append(f"Error en fila: {str(e)}")

            if errors:
                error_msg = "\n".join(errors[:5])
                return True, f"Importadas {imported_count} tareas con algunos errores:\n{error_msg}", imported_count

            return True, f"Importadas {imported_count} tareas correctamente", imported_count

        except FileNotFoundError:
            return False, "Archivo no encontrado", 0
        except Exception as e:
            return False, f"Error al importar: {str(e)}", 0