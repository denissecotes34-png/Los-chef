from uuid import uuid4

from model.categoria import Categoria


class CategoriaService:
    """Reglas de negocio de las categorías."""

    def __init__(self, categoria_repository, gasto_repository):
        self._categorias = categoria_repository
        self._gastos = gasto_repository

    def listar(self):
        return sorted(self._categorias.listar(), key=lambda c: c.nombre.lower())

    def obtener(self, uuid):
        return self._categorias.obtener(uuid)

    def crear(self, nombre):
        categoria = Categoria(str(uuid4()), self._validar_nombre(nombre))
        self._categorias.guardar(categoria)
        return categoria

    def actualizar(self, uuid, nombre):
        self._exigir_existente(uuid)
        categoria = Categoria(uuid, self._validar_nombre(nombre, uuid))
        self._categorias.guardar(categoria)
        return categoria

    def eliminar(self, uuid):
        self._exigir_existente(uuid)
        if any(g.categoria_uuid == uuid for g in self._gastos.listar()):
            raise ValueError("No se puede eliminar: la categoría tiene gastos registrados.")
        self._categorias.eliminar(uuid)

    def _exigir_existente(self, uuid):
        if self._categorias.obtener(uuid) is None:
            raise ValueError("Seleccione una categoría de la tabla.")

    def _validar_nombre(self, nombre, uuid_actual=None):
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre de la categoría es obligatorio.")
        for categoria in self._categorias.listar():
            if categoria.uuid != uuid_actual and categoria.nombre.lower() == nombre.lower():
                raise ValueError("Ya existe una categoría con ese nombre.")
        return nombre
