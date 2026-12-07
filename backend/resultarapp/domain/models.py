"""Modelo de dominio base (provisorio hasta definir los adaptadores).

Reglas: dinero en centavos enteros ARS (ADR-003), timestamps siempre en UTC,
trazabilidad obligatoria por sorteo (fuente, captura, estado y hash del payload).
"""

import hashlib
from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

BUENOS_AIRES_TZ = ZoneInfo("America/Argentina/Buenos_Aires")

# Importe en centavos de peso argentino. StrictInt rechaza floats (y bool).
Centavos = Annotated[int, Field(strict=True, ge=0)]


class Game(StrEnum):
    QUINI6 = "quini6"
    QUINIELA = "quiniela"
    LOTO_PLUS = "loto_plus"
    BRINCO = "brinco"
    TELEKINO = "telekino"


class Shift(StrEnum):
    """Turnos de quiniela."""

    PREVIA = "previa"
    PRIMERA = "primera"
    MATUTINA = "matutina"
    VESPERTINA = "vespertina"
    NOCTURNA = "nocturna"


class VerificationStatus(StrEnum):
    RAW = "raw"
    VERIFIED = "verified"
    MANUAL = "manual"


def hash_payload(payload: bytes) -> str:
    """SHA-256 hexadecimal del payload crudo tal como se capturó."""
    return hashlib.sha256(payload).hexdigest()


def _to_utc(value: datetime) -> datetime:
    return value.astimezone(UTC)


class Draw(BaseModel):
    """Un sorteo normalizado con su trazabilidad."""

    model_config = ConfigDict(frozen=True)

    game: Game
    jurisdiction: str | None = Field(default=None, description="Ej.: nacional, caba, santa_fe")
    shift: Shift | None = None
    drawn_at: AwareDatetime
    # Resultados por modalidad (ej. "tradicional": [..]); provisorio.
    results: dict[str, list[int]]
    prizes_cents: dict[str, Centavos] = Field(default_factory=dict)

    # Trazabilidad (obligatoria)
    source_url: str = Field(min_length=1)
    fetched_at: AwareDatetime
    status: VerificationStatus
    payload_hash: str = Field(pattern=r"^[0-9a-f]{64}$")

    @field_validator("drawn_at", "fetched_at")
    @classmethod
    def _normalize_utc(cls, value: datetime) -> datetime:
        return _to_utc(value)

    @property
    def drawn_at_local(self) -> datetime:
        """Hora del sorteo en America/Argentina/Buenos_Aires (para mostrar)."""
        return self.drawn_at.astimezone(BUENOS_AIRES_TZ)
