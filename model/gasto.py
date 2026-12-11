from dataclasses import dataclass
from datetime import date


@dataclass
class Gasto:
    uuid: str
    descripcion: str
    monto: float
    fecha: date
    categoria_uuid: str
