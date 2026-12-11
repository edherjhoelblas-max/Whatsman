from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class Institucion:
    nombre: str
    direccion: str
    telefono: str
    id: Optional[str] = None

    def to_dict(self):
        data = asdict(self)
        if not self.id:
            data.pop("id")
        return data

@dataclass
class Supervisor:
    nombre_completo: str
    dni: str
    telefono: str
    id: Optional[str] = None

    def to_dict(self):
        data = asdict(self)
        if not self.id:
            data.pop("id")
        return data

@dataclass
class Agente:
    nombre_completo: str
    dni: str
    telefono: str
    institucion_id: str
    supervisor_id: str
    activo: bool = True
    id: Optional[str] = None

    def to_dict(self):
        data = asdict(self)
        if not self.id:
            data.pop("id")
        return data

@dataclass
class Turno:
    agente_id: str
    institucion_id: str
    hora_entrada: Optional[str] = None
    hora_salida: Optional[str] = None
    observaciones: str = ""
    id: Optional[str] = None

    def to_dict(self):
        data = asdict(self)
        if not self.id:
            data.pop("id")
        if not self.hora_entrada:
            data.pop("hora_entrada")
        if not self.hora_salida:
            data.pop("hora_salida")
        return data

@dataclass
class Incidencia:
    turno_id: str
    agente_id: str
    tipo: str
    descripcion: str
    fecha_hora: Optional[str] = None
    id: Optional[str] = None

    def to_dict(self):
        data = asdict(self)
        if not self.id:
            data.pop("id")
        if not self.fecha_hora:
            data.pop("fecha_hora")
        return data
