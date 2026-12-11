"""Los Chef - Control de Gastos Personales.

Grupo: Los Chefs

Punto de entrada: aquí se crean las dependencias y se inyectan por constructor.
"""
import tkinter as tk

from repository.categoria_repository import CategoriaRepository
from repository.gasto_repository import GastoRepository
from service.categoria_service import CategoriaService
from service.gasto_service import GastoService
from ui.app_window import AppWindow
from ui.calendario import Calendario


def main():
    categoria_repository = CategoriaRepository()
    gasto_repository = GastoRepository()

    categoria_service = CategoriaService(categoria_repository, gasto_repository)
    gasto_service = GastoService(gasto_repository, categoria_repository)

    # Categorías iniciales
    for nombre in ("Comida", "Transporte", "Servicios", "Entretenimiento"):
        categoria_service.crear(nombre)

    root = tk.Tk()
    calendario = Calendario(root)
    AppWindow(root, categoria_service, gasto_service, calendario)
    root.mainloop()


if __name__ == "__main__":
    main()
