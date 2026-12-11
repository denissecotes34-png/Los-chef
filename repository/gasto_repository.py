class GastoRepository:
    """Almacena los gastos en memoria: {uuid: Gasto}."""

    def __init__(self):
        self._gastos = {}

    def guardar(self, gasto):
        """Crea o actualiza un gasto."""
        self._gastos[gasto.uuid] = gasto

    def obtener(self, uuid):
        return self._gastos.get(uuid)

    def listar(self):
        return list(self._gastos.values())

    def eliminar(self, uuid):
        self._gastos.pop(uuid, None)
