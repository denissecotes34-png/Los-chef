class CategoriaRepository:
    """Almacena las categorías en memoria: {uuid: Categoria}."""

    def __init__(self):
        self._categorias = {}

    def guardar(self, categoria):
        """Crea o actualiza una categoría."""
        self._categorias[categoria.uuid] = categoria

    def obtener(self, uuid):
        return self._categorias.get(uuid)

    def listar(self):
        return list(self._categorias.values())

    def eliminar(self, uuid):
        self._categorias.pop(uuid, None)
