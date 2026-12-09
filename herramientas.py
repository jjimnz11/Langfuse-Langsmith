"""Catálogo cerrado de consultas de solo lectura sobre datos ficticios."""
import json
import time
from contextvars import ContextVar

ESCENARIO = ContextVar("escenario", default="normal")
from pathlib import Path

from langchain_core.tools import tool
from pydantic import BaseModel, ConfigDict, Field

BASE = Path(__file__).resolve().parent / "datos"


class TicketArgs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    ticket_id: str = Field(pattern=r"^T-[0-9]{3}$", description="Identificador, por ejemplo T-100")


class ArticuloArgs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    articulo_id: str = Field(pattern=r"^A-[0-9]{2}$", description="Identificador, por ejemplo A-10")


def leer(nombre, identificador):
    if ESCENARIO.get() == "fallo":
        raise TimeoutError("Timeout simulado de herramienta")
    if ESCENARIO.get() == "retraso":
        time.sleep(2)
    datos = json.loads((BASE / nombre).read_text(encoding="utf-8"))
    if identificador not in datos:
        return {"ok": False, "error": "no_encontrado", "id": identificador}
    return {"ok": True, "id": identificador, **datos[identificador]}


@tool(args_schema=TicketArgs)
def consultar_ticket(ticket_id: str) -> dict:
    """Consulta el estado de un ticket ficticio y el ID de su artículo de ayuda."""
    return leer("tickets.json", ticket_id)


@tool(args_schema=ArticuloArgs)
def buscar_articulo(articulo_id: str) -> dict:
    """Obtiene una ayuda breve por ID de artículo; por ejemplo A-10."""
    return leer("articulos.json", articulo_id)


HERRAMIENTAS = {t.name: t for t in (consultar_ticket, buscar_articulo)}
