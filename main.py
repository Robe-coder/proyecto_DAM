from database.db import init_db
from gui.ui import start_gui


def main():
    """Punto de entrada principal"""
    # Inicializar base de datos
    print("Inicializando base de datos...")
    init_db()

    # Iniciar interfaz gráfica
    print("Iniciando aplicación...")
    start_gui()


if __name__ == "__main__":
    main()