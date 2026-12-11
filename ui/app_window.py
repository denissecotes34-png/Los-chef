import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

TODAS = "Todas"


class AppWindow:
    """Interfaz gráfica. Solo habla con los servicios, nunca con los repositorios."""

    def __init__(self, root, categoria_service, gasto_service, calendario):
        self._root = root
        self._categoria_service = categoria_service
        self._gasto_service = gasto_service
        self._calendario = calendario
        self._categorias = []

        root.title("Los Chef - Control de Gastos Personales")
        root.geometry("900x600")
        root.minsize(820, 520)

        ttk.Label(root, text="Los Chef", font=("TkDefaultFont", 18, "bold")).pack(pady=(10, 0))
        ttk.Label(root, text="Control de Gastos Personales").pack()

        pestanas = ttk.Notebook(root)
        pestanas.pack(fill="both", expand=True, padx=10, pady=10)
        tab_gastos = ttk.Frame(pestanas, padding=10)
        tab_categorias = ttk.Frame(pestanas, padding=10)
        pestanas.add(tab_gastos, text="Gastos")
        pestanas.add(tab_categorias, text="Categorías")

        self._crear_tab_gastos(tab_gastos)
        self._crear_tab_categorias(tab_categorias)
        self._refrescar_categorias()
        self._limpiar_gasto()

    # ---------- Construcción de la interfaz ----------
    def _crear_tab_gastos(self, tab):
        formulario = ttk.LabelFrame(tab, text="Datos del gasto", padding=8)
        formulario.pack(fill="x")
        formulario.columnconfigure(1, weight=1)

        self._descripcion = tk.StringVar()
        self._monto = tk.StringVar()
        self._fecha = tk.StringVar()

        ttk.Label(formulario, text="Descripción:").grid(row=0, column=0, sticky="w")
        ttk.Entry(formulario, textvariable=self._descripcion).grid(
            row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(formulario, text="Monto (RD$):").grid(row=0, column=2, sticky="w")
        ttk.Entry(formulario, textvariable=self._monto, width=18).grid(
            row=0, column=3, sticky="w", padx=5)

        ttk.Label(formulario, text="Categoría:").grid(row=1, column=0, sticky="w")
        self._combo_categoria = ttk.Combobox(formulario, state="readonly")
        self._combo_categoria.grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(formulario, text="Fecha:").grid(row=1, column=2, sticky="w")
        self._campo_fecha(formulario, self._fecha).grid(row=1, column=3, sticky="w", padx=5)

        self._botones(formulario, [
            ("Agregar", self._agregar_gasto),
            ("Actualizar", self._actualizar_gasto),
            ("Eliminar", self._eliminar_gasto),
            ("Limpiar", self._limpiar_gasto),
        ]).grid(row=2, column=0, columnspan=4, pady=(8, 0))

        filtros = ttk.LabelFrame(tab, text="Filtros", padding=8)
        filtros.pack(fill="x", pady=8)

        self._desde = tk.StringVar()
        self._hasta = tk.StringVar()
        ttk.Label(filtros, text="Categoría:").pack(side="left")
        self._combo_filtro = ttk.Combobox(filtros, state="readonly", width=18)
        self._combo_filtro.pack(side="left", padx=5)
        ttk.Label(filtros, text="Desde:").pack(side="left")
        self._campo_fecha(filtros, self._desde).pack(side="left", padx=5)
        ttk.Label(filtros, text="Hasta:").pack(side="left")
        self._campo_fecha(filtros, self._hasta).pack(side="left", padx=5)
        ttk.Button(filtros, text="Filtrar", command=self._aplicar_filtros).pack(side="left", padx=3)
        ttk.Button(filtros, text="Quitar", command=self._quitar_filtros).pack(side="left")

        self._etiqueta_total = ttk.Label(tab, font=("TkDefaultFont", 12, "bold"))
        self._etiqueta_total.pack(side="bottom", anchor="e", pady=(8, 0))

        self._tabla_gastos = self._crear_tabla(tab, [
            ("fecha", "Fecha", 100), ("descripcion", "Descripción", 320),
            ("categoria", "Categoría", 160), ("monto", "Monto (RD$)", 120),
        ])
        self._tabla_gastos.column("monto", anchor="e")
        self._tabla_gastos.bind("<<TreeviewSelect>>", self._seleccionar_gasto)

    def _crear_tab_categorias(self, tab):
        formulario = ttk.LabelFrame(tab, text="Datos de la categoría", padding=8)
        formulario.pack(fill="x", pady=(0, 8))
        formulario.columnconfigure(1, weight=1)

        self._nombre_categoria = tk.StringVar()
        ttk.Label(formulario, text="Nombre:").grid(row=0, column=0)
        ttk.Entry(formulario, textvariable=self._nombre_categoria).grid(
            row=0, column=1, sticky="ew", padx=5)

        self._botones(formulario, [
            ("Agregar", self._agregar_categoria),
            ("Actualizar", self._actualizar_categoria),
            ("Eliminar", self._eliminar_categoria),
            ("Limpiar", self._limpiar_categoria),
        ]).grid(row=1, column=0, columnspan=2, pady=(8, 0))

        self._tabla_categorias = self._crear_tabla(tab, [("nombre", "Categoría", 300)])
        self._tabla_categorias.bind("<<TreeviewSelect>>", self._seleccionar_categoria)

    def _campo_fecha(self, padre, variable):
        marco = ttk.Frame(padre)
        ttk.Entry(marco, textvariable=variable, width=11).pack(side="left")
        ttk.Button(marco, text="📅", width=3,
                   command=lambda: self._calendario.abrir(variable)).pack(side="left")
        return marco

    @staticmethod
    def _botones(padre, acciones):
        marco = ttk.Frame(padre)
        for texto, comando in acciones:
            ttk.Button(marco, text=texto, command=comando).pack(side="left", padx=3)
        return marco

    @staticmethod
    def _crear_tabla(padre, columnas):
        marco = ttk.Frame(padre)
        marco.pack(fill="both", expand=True)
        tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas],
                             show="headings", selectmode="browse")
        for clave, titulo, ancho in columnas:
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho)
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return tabla

    # ---------- Categorías ----------
    def _agregar_categoria(self):
        if self._ejecutar(lambda: self._categoria_service.crear(self._nombre_categoria.get())):
            self._despues_de_cambiar_categorias()

    def _actualizar_categoria(self):
        uuid = self._seleccion(self._tabla_categorias)
        if self._ejecutar(lambda: self._categoria_service.actualizar(
                uuid, self._nombre_categoria.get())):
            self._despues_de_cambiar_categorias()

    def _eliminar_categoria(self):
        uuid = self._seleccion(self._tabla_categorias)
        if uuid and not messagebox.askyesno("Confirmar", "¿Eliminar la categoría seleccionada?"):
            return
        if self._ejecutar(lambda: self._categoria_service.eliminar(uuid)):
            self._despues_de_cambiar_categorias()

    def _seleccionar_categoria(self, _evento):
        categoria = self._categoria_service.obtener(self._seleccion(self._tabla_categorias))
        if categoria:
            self._nombre_categoria.set(categoria.nombre)

    def _limpiar_categoria(self):
        self._nombre_categoria.set("")
        self._tabla_categorias.selection_set(())

    def _despues_de_cambiar_categorias(self):
        self._limpiar_categoria()
        self._refrescar_categorias()
        self._refrescar_gastos()

    def _refrescar_categorias(self):
        # Recordar lo elegido en los combos para no perderlo al recargar
        elegida = self._uuid_del_combo(self._combo_categoria)
        filtrada = self._uuid_del_combo(self._combo_filtro, desplazamiento=1)

        self._categorias = self._categoria_service.listar()
        nombres = [c.nombre for c in self._categorias]
        uuids = [c.uuid for c in self._categorias]

        self._combo_categoria["values"] = nombres
        self._combo_categoria.set("")
        if elegida in uuids:
            self._combo_categoria.current(uuids.index(elegida))

        self._combo_filtro["values"] = [TODAS] + nombres
        self._combo_filtro.current(uuids.index(filtrada) + 1 if filtrada in uuids else 0)

        self._tabla_categorias.delete(*self._tabla_categorias.get_children())
        for categoria in self._categorias:
            self._tabla_categorias.insert("", "end", iid=categoria.uuid,
                                          values=(categoria.nombre,))

    # ---------- Gastos ----------
    def _datos_gasto(self):
        return (self._descripcion.get(), self._monto.get(), self._fecha.get(),
                self._uuid_del_combo(self._combo_categoria))

    def _agregar_gasto(self):
        if self._ejecutar(lambda: self._gasto_service.crear(*self._datos_gasto())):
            self._limpiar_gasto()

    def _actualizar_gasto(self):
        uuid = self._seleccion(self._tabla_gastos)
        if self._ejecutar(lambda: self._gasto_service.actualizar(uuid, *self._datos_gasto())):
            self._limpiar_gasto()

    def _eliminar_gasto(self):
        uuid = self._seleccion(self._tabla_gastos)
        if uuid and not messagebox.askyesno("Confirmar", "¿Eliminar el gasto seleccionado?"):
            return
        if self._ejecutar(lambda: self._gasto_service.eliminar(uuid)):
            self._limpiar_gasto()

    def _seleccionar_gasto(self, _evento):
        gasto = self._gasto_service.obtener(self._seleccion(self._tabla_gastos))
        if gasto:
            self._descripcion.set(gasto.descripcion)
            self._monto.set(f"{gasto.monto:.2f}")
            self._fecha.set(gasto.fecha.isoformat())
            self._combo_categoria.current(
                [c.uuid for c in self._categorias].index(gasto.categoria_uuid))

    def _limpiar_gasto(self):
        self._descripcion.set("")
        self._monto.set("")
        self._fecha.set(date.today().isoformat())
        self._combo_categoria.set("")
        self._tabla_gastos.selection_set(())
        self._refrescar_gastos()

    def _aplicar_filtros(self):
        self._refrescar_gastos()

    def _quitar_filtros(self):
        self._combo_filtro.current(0)
        self._desde.set("")
        self._hasta.set("")
        self._refrescar_gastos()

    def _refrescar_gastos(self):
        try:
            gastos = self._gasto_service.filtrar(
                self._uuid_del_combo(self._combo_filtro, desplazamiento=1),
                self._desde.get(), self._hasta.get())
        except ValueError as error:
            messagebox.showwarning("Filtro no válido", str(error))
            return

        nombres = {c.uuid: c.nombre for c in self._categorias}
        self._tabla_gastos.delete(*self._tabla_gastos.get_children())
        for gasto in gastos:
            self._tabla_gastos.insert("", "end", iid=gasto.uuid, values=(
                gasto.fecha.isoformat(), gasto.descripcion,
                nombres[gasto.categoria_uuid], f"{gasto.monto:,.2f}"))

        self._etiqueta_total.config(text=(
            f"Total mostrado: RD$ {self._gasto_service.total(gastos):,.2f}     "
            f"Total general: RD$ {self._gasto_service.total():,.2f}"))

    # ---------- Utilidades ----------
    def _uuid_del_combo(self, combo, desplazamiento=0):
        indice = combo.current() - desplazamiento
        return self._categorias[indice].uuid if 0 <= indice < len(self._categorias) else None

    @staticmethod
    def _seleccion(tabla):
        seleccion = tabla.selection()
        return seleccion[0] if seleccion else None

    @staticmethod
    def _ejecutar(accion):
        """Ejecuta una acción y muestra los errores de validación al usuario."""
        try:
            accion()
            return True
        except ValueError as error:
            messagebox.showwarning("Atención", str(error))
            return False
