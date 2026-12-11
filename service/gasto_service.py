from datetime import datetime
from math import isfinite
from uuid import uuid4

from model.gasto import Gasto


class GastoService:
    """Reglas de negocio de los gastos."""

    def __init__(self, gasto_repository, categoria_repository):
        self._gastos = gasto_repository
        self._categorias = categoria_repository

    def crear(self, descripcion, monto, fecha, categoria_uuid):
        gasto = self._construir(str(uuid4()), descripcion, monto, fecha, categoria_uuid)
        self._gastos.guardar(gasto)
        return gasto

    def actualizar(self, uuid, descripcion, monto, fecha, categoria_uuid):
        self._exigir_existente(uuid)
        gasto = self._construir(uuid, descripcion, monto, fecha, categoria_uuid)
        self._gastos.guardar(gasto)
        return gasto

    def eliminar(self, uuid):
        self._exigir_existente(uuid)
        self._gastos.eliminar(uuid)

    def obtener(self, uuid):
        return self._gastos.obtener(uuid)

    def filtrar(self, categoria_uuid=None, desde="", hasta=""):
        """Devuelve los gastos que cumplen los filtros (vacío = sin filtro)."""
        inicio = self._leer_fecha(desde) if desde.strip() else None
        fin = self._leer_fecha(hasta) if hasta.strip() else None
        if inicio and fin and inicio > fin:
            raise ValueError("La fecha 'Desde' no puede ser mayor que 'Hasta'.")

        resultado = [
            g for g in self._gastos.listar()
            if (categoria_uuid is None or g.categoria_uuid == categoria_uuid)
            and (inicio is None or g.fecha >= inicio)
            and (fin is None or g.fecha <= fin)
        ]
        return sorted(resultado, key=lambda g: g.fecha, reverse=True)

    def total(self, gastos=None):
        """Suma los gastos recibidos; si no se pasan, suma todos."""
        if gastos is None:
            gastos = self._gastos.listar()
        return round(sum(g.monto for g in gastos), 2)

    def _exigir_existente(self, uuid):
        if self._gastos.obtener(uuid) is None:
            raise ValueError("Seleccione un gasto de la tabla.")

    def _construir(self, uuid, descripcion, monto, fecha, categoria_uuid):
        descripcion = descripcion.strip()
        if not descripcion:
            raise ValueError("La descripción es obligatoria.")
        try:
            valor = float(monto.strip().replace(",", ""))
        except ValueError:
            raise ValueError("El monto debe ser un número (ej. 1,500.50).") from None
        if not isfinite(valor) or round(valor, 2) <= 0:
            raise ValueError("El monto debe ser mayor que cero.")
        if self._categorias.obtener(categoria_uuid) is None:
            raise ValueError("Seleccione una categoría.")
        return Gasto(uuid, descripcion, round(valor, 2), self._leer_fecha(fecha), categoria_uuid)

    @staticmethod
    def _leer_fecha(texto):
        try:
            return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Fecha no válida. Use el formato AAAA-MM-DD.") from None
