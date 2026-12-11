import calendar
import tkinter as tk
from datetime import date
from tkinter import ttk

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


class Calendario:
    """Ventana emergente para elegir una fecha (no requiere librerías externas)."""

    def __init__(self, padre):
        self._padre = padre
        self._ventana = None

    def abrir(self, variable):
        """Muestra el calendario y escribe la fecha elegida en la variable."""
        self._cerrar()
        try:
            inicial = date.fromisoformat(variable.get())
        except ValueError:
            inicial = date.today()
        self._anio, self._mes = inicial.year, inicial.month
        self._variable = variable

        self._ventana = tk.Toplevel(self._padre)
        self._ventana.title("Seleccionar fecha")
        self._ventana.resizable(False, False)
        self._ventana.transient(self._padre)
        self._marco = ttk.Frame(self._ventana, padding=8)
        self._marco.pack()
        self._dibujar()
        self._ventana.wait_visibility()
        self._ventana.grab_set()

    def _dibujar(self):
        for widget in self._marco.winfo_children():
            widget.destroy()

        ttk.Button(self._marco, text="<", width=3,
                   command=lambda: self._mover(-1)).grid(row=0, column=0)
        ttk.Label(self._marco, text=f"{MESES[self._mes - 1]} {self._anio}",
                  anchor="center").grid(row=0, column=1, columnspan=5, sticky="ew")
        ttk.Button(self._marco, text=">", width=3,
                   command=lambda: self._mover(1)).grid(row=0, column=6)

        for columna, dia in enumerate(["Lu", "Ma", "Mi", "Ju", "Vi", "Sá", "Do"]):
            ttk.Label(self._marco, text=dia, anchor="center").grid(row=1, column=columna)

        for fila, semana in enumerate(calendar.monthcalendar(self._anio, self._mes), start=2):
            for columna, dia in enumerate(semana):
                if dia:
                    ttk.Button(self._marco, text=str(dia), width=3,
                               command=lambda d=dia: self._elegir(d)).grid(row=fila, column=columna)

    def _mover(self, paso):
        indice = self._anio * 12 + (self._mes - 1) + paso
        self._anio, self._mes = indice // 12, indice % 12 + 1
        self._dibujar()

    def _elegir(self, dia):
        self._variable.set(date(self._anio, self._mes, dia).isoformat())
        self._cerrar()

    def _cerrar(self):
        if self._ventana is not None:
            self._ventana.destroy()
            self._ventana = None
