import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import customtkinter as ctk
from database.repository import TaskRepository


class ChartGenerator:
    """Generador de gráficos estadísticos"""

    @staticmethod
    def show_dashboard(parent):
        """
        Muestra una ventana con dashboard de gráficos
        parent: ventana padre (para centrar la ventana)
        """
        # Crear ventana emergente
        dashboard_window = ctk.CTkToplevel(parent)
        dashboard_window.title("📊 Dashboard de Estadísticas")
        dashboard_window.geometry("1000x700")

        # Obtener datos
        tasks = TaskRepository.get_all()
        stats = TaskRepository.get_statistics()

        if stats['total'] == 0:
            # Si no hay tareas, mostrar mensaje
            ctk.CTkLabel(
                dashboard_window,
                text="⚠️ No hay tareas para mostrar estadísticas",
                font=ctk.CTkFont(size=18, weight="bold")
            ).pack(expand=True)
            return

        # Crear figura con 3 subplots
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 4))
        fig.patch.set_facecolor('#2b2b2b')  # Fondo oscuro

        # ============= GRÁFICO 1: PASTEL (Completadas vs Pendientes) =============
        ChartGenerator._create_completion_pie_chart(ax1, stats)

        # ============= GRÁFICO 2: BARRAS (Por Prioridad) =============
        ChartGenerator._create_priority_bar_chart(ax2, tasks)

        # ============= GRÁFICO 3: BARRAS (Por Categoría) =============
        ChartGenerator._create_category_bar_chart(ax3, tasks)

        # Ajustar espaciado
        plt.tight_layout()

        # Integrar matplotlib en CustomTkinter
        canvas = FigureCanvasTkAgg(fig, dashboard_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Botón para cerrar
        ctk.CTkButton(
            dashboard_window,
            text="❌ Cerrar Dashboard",
            command=dashboard_window.destroy,
            fg_color="#e74c3c",
            hover_color="#c0392b"
        ).pack(pady=10)

    @staticmethod
    def _create_completion_pie_chart(ax, stats):
        """Crea gráfico de pastel: Completadas vs Pendientes"""
        # Datos
        labels = ['Completadas', 'Pendientes']
        sizes = [stats['completed'], stats['pending']]
        colors = ['#2ecc71', '#e74c3c']
        explode = (0.1, 0)  # "Explotar" el primer segmento

        # Crear gráfico
        ax.pie(sizes, explode=explode, labels=labels, colors=colors,
               autopct='%1.1f%%', shadow=True, startangle=90,
               textprops={'color': 'white', 'fontsize': 10})

        ax.set_title('Estado de Tareas', color='white', fontsize=12, fontweight='bold')
        ax.set_facecolor('#2b2b2b')

    @staticmethod
    def _create_priority_bar_chart(ax, tasks):
        """Crea gráfico de barras: Tareas por Prioridad"""
        # Contar tareas por prioridad
        priority_count = {1: 0, 2: 0, 3: 0}
        for task in tasks:
            priority_count[task.priority] += 1

        # Datos
        priorities = ['Baja (1)', 'Media (2)', 'Alta (3)']
        counts = [priority_count[1], priority_count[2], priority_count[3]]
        colors = ['#2ecc71', '#f39c12', '#e74c3c']

        # Crear gráfico
        bars = ax.bar(priorities, counts, color=colors, edgecolor='white', linewidth=1.5)

        # Añadir números encima de las barras
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', color='white', fontweight='bold')

        ax.set_title('Tareas por Prioridad', color='white', fontsize=12, fontweight='bold')
        ax.set_ylabel('Cantidad', color='white')
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    @staticmethod
    def _create_category_bar_chart(ax, tasks):
        """Crea gráfico de barras: Tareas por Categoría"""
        # Contar tareas por categoría
        category_count = {}
        for task in tasks:
            category = task.category if task.category else 'Sin categoría'
            category_count[category] = category_count.get(category, 0) + 1

        # Si hay muchas categorías, mostrar solo las top 5
        if len(category_count) > 5:
            sorted_categories = sorted(category_count.items(), key=lambda x: x[1], reverse=True)
            top_5 = dict(sorted_categories[:5])
            others_count = sum(count for cat, count in sorted_categories[5:])
            if others_count > 0:
                top_5['Otras'] = others_count
            category_count = top_5

        # Datos
        categories = list(category_count.keys())
        counts = list(category_count.values())
        colors = ['#3498db'] * len(categories)

        # Crear gráfico
        bars = ax.bar(categories, counts, color=colors, edgecolor='white', linewidth=1.5)

        # Añadir números encima de las barras
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', color='white', fontweight='bold')

        ax.set_title('Tareas por Categoría', color='white', fontsize=12, fontweight='bold')
        ax.set_ylabel('Cantidad', color='white')
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white', labelrotation=45)
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        # Rotar etiquetas del eje X si son largas
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')