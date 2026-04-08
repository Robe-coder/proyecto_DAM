import customtkinter as ctk
from tkinter import messagebox, filedialog
from database.repository import TaskRepository
from models.task import Task
from utils.validators import TaskValidator, DateHelper
from utils.export_import import DataExporter, DataImporter
from utils.charts import ChartGenerator

# Configuración del tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class TaskManagerApp(ctk.CTk):
    """Aplicación principal del gestor de tareas"""

    def __init__(self):
        super().__init__()

        # Configuración de la ventana
        self.title("Gestor de Tareas Profesional")
        self.geometry("1200x700")

        # Variables
        self.selected_task_id = None
        self.filter_category = None
        self.filter_priority = None
        self.filter_completed = None

        # Crear interfaz
        self.create_widgets()
        self.load_tasks()
        self.update_statistics()

    def create_widgets(self):
        """Crea todos los widgets de la interfaz"""

        # ============== PANEL IZQUIERDO (Formulario) ==============
        self.left_panel = ctk.CTkFrame(self, width=400)
        self.left_panel.pack(side="left", fill="both", padx=10, pady=10)
        self.left_panel.pack_propagate(False)

        # Título del panel
        ctk.CTkLabel(
            self.left_panel,
            text="📝 Nueva Tarea",
        ).pack(pady=10)

        # Formulario
        # Formulario (con scroll)
        form_frame = ctk.CTkScrollableFrame(self.left_panel)
        form_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Título
        ctk.CTkLabel(form_frame, text="Título *", anchor="w").pack(fill="x", padx=10, pady=(10, 0))
        self.title_entry = ctk.CTkEntry(form_frame, placeholder_text="Ej: Completar informe")
        self.title_entry.pack(fill="x", padx=10, pady=(0, 10))

        # Descripción
        ctk.CTkLabel(form_frame, text="Descripción", anchor="w").pack(fill="x", padx=10)
        self.description_text = ctk.CTkTextbox(form_frame, height=80)
        self.description_text.pack(fill="x", padx=10, pady=(0, 10))

        # Categoría
        ctk.CTkLabel(form_frame, text="Categoría", anchor="w").pack(fill="x", padx=10)
        self.category_entry = ctk.CTkEntry(form_frame, placeholder_text="Ej: Trabajo, Personal")
        self.category_entry.pack(fill="x", padx=10, pady=(0, 10))

        # Etiquetas
        ctk.CTkLabel(form_frame, text="Etiquetas (separadas por comas)", anchor="w").pack(fill="x", padx=10)
        self.tags_entry = ctk.CTkEntry(form_frame, placeholder_text="Ej: urgente, revisar")
        self.tags_entry.pack(fill="x", padx=10, pady=(0, 10))

        # Prioridad
        ctk.CTkLabel(form_frame, text="Prioridad", anchor="w").pack(fill="x", padx=10)
        self.priority_var = ctk.StringVar(value="2")
        priority_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        priority_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkRadioButton(
            priority_frame, text="🟢 Baja (1)", variable=self.priority_var, value="1"
        ).pack(side="left", padx=5)
        ctk.CTkRadioButton(
            priority_frame, text="🟡 Media (2)", variable=self.priority_var, value="2"
        ).pack(side="left", padx=5)
        ctk.CTkRadioButton(
            priority_frame, text="🔴 Alta (3)", variable=self.priority_var, value="3"
        ).pack(side="left", padx=5)

        # Fecha de vencimiento
        ctk.CTkLabel(form_frame, text="Fecha de vencimiento (YYYY-MM-DD)", anchor="w").pack(fill="x", padx=10)
        self.due_date_entry = ctk.CTkEntry(form_frame, placeholder_text="Ej: 2026-02-15")
        self.due_date_entry.pack(fill="x", padx=10, pady=(0, 10))

        # Botones de acción
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=10)

        self.save_button = ctk.CTkButton(
            button_frame,
            text="💾 Guardar Tarea",
            command=self.save_task,
            fg_color="#2ecc71",
            hover_color="#27ae60"
        )
        self.save_button.pack(fill="x", pady=2)

        self.clear_button = ctk.CTkButton(
            button_frame,
            text="🗑️ Limpiar Formulario",
            command=self.clear_form,
            fg_color="#95a5a6",
            hover_color="#7f8c8d"
        )
        self.clear_button.pack(fill="x", pady=2)

        # Separador
        ctk.CTkLabel(form_frame, text="").pack(pady=5)
        ctk.CTkLabel(form_frame, text="📊 Gestión de Datos",
                     font=ctk.CTkFont(size=14, weight="bold")).pack()

        # Botones de Exportar/Importar
        export_import_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        export_import_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            export_import_frame,
            text="📥 Exportar JSON",
            command=self.export_json,
            fg_color="#3498db",
            hover_color="#2980b9"
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            export_import_frame,
            text="📥 Exportar CSV",
            command=self.export_csv,
            fg_color="#3498db",
            hover_color="#2980b9"
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            export_import_frame,
            text="📤 Importar JSON",
            command=self.import_json,
            fg_color="#9b59b6",
            hover_color="#8e44ad"
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            export_import_frame,
            text="📤 Importar CSV",
            command=self.import_csv,
            fg_color="#9b59b6",
            hover_color="#8e44ad"
        ).pack(fill="x", pady=2)

        # Separador
        ctk.CTkLabel(form_frame, text="").pack(pady=5)

        # Botón de Dashboard
        ctk.CTkButton(
            export_import_frame,
            text="📊 Ver Dashboard",
            command=lambda: ChartGenerator.show_dashboard(self),
            fg_color="#16a085",
            hover_color="#138d75"
        ).pack(fill="x", pady=2)

        # ============== PANEL DERECHO (Lista y Estadísticas) ==============
        self.right_panel = ctk.CTkFrame(self)
        self.right_panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Estadísticas
        stats_frame = ctk.CTkFrame(self.right_panel)
        stats_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            stats_frame,
            text="📊 Estadísticas",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=5)

        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text="",
            font=ctk.CTkFont(size=14)
        )
        self.stats_label.pack(pady=5)

        # Filtros
        filter_frame = ctk.CTkFrame(self.right_panel)
        filter_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(filter_frame, text="🔍 Filtros:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)

        ctk.CTkButton(
            filter_frame, text="Todas", width=80,
            command=lambda: self.apply_filter(None, None, None)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            filter_frame, text="Pendientes", width=100,
            command=lambda: self.apply_filter(None, None, 0),
            fg_color="#e74c3c"
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            filter_frame, text="Completadas", width=100,
            command=lambda: self.apply_filter(None, None, 1),
            fg_color="#2ecc71"
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            filter_frame, text="Alta Prioridad", width=120,
            command=lambda: self.apply_filter(None, 3, None),
            fg_color="#e67e22"
        ).pack(side="left", padx=2)

        # Lista de tareas
        list_frame = ctk.CTkFrame(self.right_panel)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            list_frame,
            text="📋 Lista de Tareas",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=10)

        # ScrollableFrame para las tareas
        self.tasks_container = ctk.CTkScrollableFrame(list_frame)
        self.tasks_container.pack(fill="both", expand=True, padx=10, pady=10)

    def clear_form(self):
        """Limpia el formulario"""
        self.title_entry.delete(0, "end")
        self.description_text.delete("1.0", "end")
        self.category_entry.delete(0, "end")
        self.tags_entry.delete(0, "end")
        self.priority_var.set("2")
        self.due_date_entry.delete(0, "end")
        self.selected_task_id = None
        self.save_button.configure(text="💾 Guardar Tarea")

    def save_task(self):
        """Guarda o actualiza una tarea"""
        # Obtener datos del formulario
        title = self.title_entry.get().strip()
        description = self.description_text.get("1.0", "end").strip()
        category = self.category_entry.get().strip()
        tags = self.tags_entry.get().strip()
        priority = int(self.priority_var.get())
        due_date = self.due_date_entry.get().strip() or None

        # Crear objeto Task
        if self.selected_task_id:
            # Actualizar tarea existente
            task = TaskRepository.get_by_id(self.selected_task_id)
            task.title = title
            task.description = description
            task.category = category
            task.tags = tags
            task.priority = priority
            task.due_date = due_date
        else:
            # Crear nueva tarea
            task = Task(
                title=title,
                description=description,
                category=category,
                tags=tags,
                priority=priority,
                due_date=due_date
            )

        # Validar
        is_valid, errors = TaskValidator.validate_task(task)
        if not is_valid:
            messagebox.showerror("Error de validación", "\n".join(errors))
            return

        # Guardar
        if self.selected_task_id:
            TaskRepository.update(task)
            messagebox.showinfo("Éxito", "Tarea actualizada correctamente")
        else:
            TaskRepository.create(task)
            messagebox.showinfo("Éxito", "Tarea creada correctamente")

        # Limpiar y recargar
        self.clear_form()
        self.load_tasks()
        self.update_statistics()

    def load_tasks(self):
        """Carga y muestra las tareas"""
        # Limpiar contenedor
        for widget in self.tasks_container.winfo_children():
            widget.destroy()

        # Obtener tareas (con filtros si aplica)
        if any([self.filter_category, self.filter_priority is not None, self.filter_completed is not None]):
            tasks = TaskRepository.get_by_filter(
                category=self.filter_category,
                priority=self.filter_priority,
                completed=self.filter_completed
            )
        else:
            tasks = TaskRepository.get_all()

        # Mostrar cada tarea
        for task in tasks:
            self.create_task_card(task)

    def create_task_card(self, task):
        """Crea una tarjeta visual para una tarea"""
        # Color según prioridad
        priority_colors = {
            1: "#2ecc71",  # Verde
            2: "#f39c12",  # Naranja
            3: "#e74c3c"  # Rojo
        }

        # Frame de la tarea
        task_frame = ctk.CTkFrame(
            self.tasks_container,
            fg_color=priority_colors.get(task.priority, "#34495e"),
            corner_radius=10
        )
        task_frame.pack(fill="x", pady=5, padx=5)

        # Contenido
        content_frame = ctk.CTkFrame(task_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=10, pady=10)

        # Título y estado
        status = "✅" if task.completed else "❌"
        title_text = f"{status} {task.title}"

        if task.completed:
            title_text = f"~~{title_text}~~"

        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        title_label.pack(fill="x")

        # Información adicional
        info_parts = []
        if task.category:
            info_parts.append(f"📁 {task.category}")
        if task.tags:
            info_parts.append(f"🏷️ {task.tags}")
        if task.due_date:
            days = DateHelper.days_until_due(task.due_date)
            if days is not None:
                if days < 0:
                    info_parts.append(f"⏰ Vencida hace {abs(days)} días")
                elif days == 0:
                    info_parts.append(f"⏰ Vence HOY")
                else:
                    info_parts.append(f"📅 Vence en {days} días")

        if info_parts:
            ctk.CTkLabel(
                content_frame,
                text=" | ".join(info_parts),
                font=ctk.CTkFont(size=12),
                anchor="w",
                text_color="#ecf0f1"
            ).pack(fill="x")

        # Botones de acción
        button_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(5, 0))

        ctk.CTkButton(
            button_frame,
            text="✏️ Editar",
            width=80,
            command=lambda t=task: self.edit_task(t)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            button_frame,
            text="✓ Completar" if not task.completed else "↺ Reabrir",
            width=100,
            command=lambda tid=task.id: self.toggle_complete(tid),
            fg_color="#27ae60" if not task.completed else "#95a5a6"
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            button_frame,
            text="🗑️ Eliminar",
            width=80,
            command=lambda tid=task.id: self.delete_task(tid),
            fg_color="#c0392b",
            hover_color="#a93226"
        ).pack(side="left", padx=2)

    def edit_task(self, task):
        """Carga una tarea en el formulario para editarla"""
        self.selected_task_id = task.id

        self.title_entry.delete(0, "end")
        self.title_entry.insert(0, task.title)

        self.description_text.delete("1.0", "end")
        self.description_text.insert("1.0", task.description)

        self.category_entry.delete(0, "end")
        self.category_entry.insert(0, task.category)

        self.tags_entry.delete(0, "end")
        self.tags_entry.insert(0, task.tags)

        self.priority_var.set(str(task.priority))

        self.due_date_entry.delete(0, "end")
        if task.due_date:
            self.due_date_entry.insert(0, task.due_date)

        self.save_button.configure(text="💾 Actualizar Tarea")

    def toggle_complete(self, task_id):
        """Marca/desmarca una tarea como completada"""
        TaskRepository.toggle_completed(task_id)
        self.load_tasks()
        self.update_statistics()

    def delete_task(self, task_id):
        """Elimina una tarea"""
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar esta tarea?"):
            TaskRepository.delete(task_id)
            self.load_tasks()
            self.update_statistics()
            messagebox.showinfo("Éxito", "Tarea eliminada")

    def apply_filter(self, category, priority, completed):
        """Aplica filtros a la lista de tareas"""
        self.filter_category = category
        self.filter_priority = priority
        self.filter_completed = completed
        self.load_tasks()

    def update_statistics(self):
        """Actualiza las estadísticas mostradas"""
        stats = TaskRepository.get_statistics()

        stats_text = f"""
        Total: {stats['total']} tareas
        ✅ Completadas: {stats['completed']}
        ❌ Pendientes: {stats['pending']}
        📊 Progreso: {stats['percentage']}%
        """

        self.stats_label.configure(text=stats_text)

    def export_json(self):
        """Exporta las tareas a JSON"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Guardar como JSON"
        )

        if filepath:
            success, message = DataExporter.export_to_json(filepath)
            if success:
                messagebox.showinfo("Éxito", message)
            else:
                messagebox.showerror("Error", message)

    def export_csv(self):
        """Exporta las tareas a CSV"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Guardar como CSV"
        )

        if filepath:
            success, message = DataExporter.export_to_csv(filepath)
            if success:
                messagebox.showinfo("Éxito", message)
            else:
                messagebox.showerror("Error", message)

    def import_json(self):
        """Importa tareas desde JSON"""
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Seleccionar archivo JSON"
        )

        if filepath:
            success, message, count = DataImporter.import_from_json(filepath)
            if success:
                messagebox.showinfo("Éxito", message)
                self.load_tasks()
                self.update_statistics()
            else:
                messagebox.showerror("Error", message)

    def import_csv(self):
        """Importa tareas desde CSV"""
        filepath = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Seleccionar archivo CSV"
        )

        if filepath:
            success, message, count = DataImporter.import_from_csv(filepath)
            if success:
                messagebox.showinfo("Éxito", message)
                self.load_tasks()
                self.update_statistics()
            else:
                messagebox.showerror("Error", message)


def start_gui():
    """Inicia la interfaz gráfica"""
    app = TaskManagerApp()
    app.mainloop()