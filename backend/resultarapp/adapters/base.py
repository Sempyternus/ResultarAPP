"""Contrato de los adaptadores de lotería.

Un adaptador separa dos pasos:
- `fetch()`: obtiene el payload crudo de la fuente (única parte que usa red; NO se llama en tests).
- `parse()`: función pura que convierte el payload en sorteos normalizados (se testea con fixtures).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from resultarapp.domain import Draw, Game, hash_payload


class ParseError(Exception):
    """El payload no tiene el formato esperado (la fuente cambió o está dañada)."""


@dataclass(frozen=True)
class RawCapture:
    """Payload crudo tal como se capturó, con su origen y momento."""

    payload: bytes
    source_url: str
    fetched_at: datetime  # con zona horaria

    @property
    def payload_hash(self) -> str:
        return hash_payload(self.payload)


class LotteryAdapter(ABC):
    name: str  # identificador único, ej. "quini6_oficial"
    game: Game

    @abstractmethod
    def fetch(self) -> RawCapture:
        """Descarga el payload crudo de la fuente. Usa red."""

    @abstractmethod
    def parse(self, capture: RawCapture) -> list[Draw]:
        """Convierte el payload en sorteos con estado RAW. Pura: sin red ni reloj."""

    def run(self) -> list[Draw]:
        return self.parse(self.fetch())
