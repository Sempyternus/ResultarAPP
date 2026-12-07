"""Entrada manual de un sorteo, validada por juego (BR-005, BR-010, BR-020)."""

import json
from datetime import UTC, datetime

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    field_validator,
    model_validator,
)

from resultarapp.domain import Centavos, Game, Shift

# Modalidades de Quini 6: 6 números entre 00 y 45 cada una (BR-010, confirmado).
# Premio Extra queda fuera hasta confirmar su regla (BR-015).
QUINI6_MODALITIES = ("tradicional", "la_segunda", "revancha", "siempre_sale")
QUINI6_NUMBERS = 6
QUINI6_MIN = 0
QUINI6_MAX = 45
QUINIELA_KEY = "principal"
QUINIELA_POSITIONS = 20
QUINIELA_MAX = 9999


def _validate_quini6(results: dict[str, list[int]]) -> None:
    if set(results) != set(QUINI6_MODALITIES):
        raise ValueError(f"Quini 6 requiere exactamente las modalidades {QUINI6_MODALITIES}")
    for name, numbers in results.items():
        if len(numbers) != QUINI6_NUMBERS or len(set(numbers)) != QUINI6_NUMBERS:
            raise ValueError(f"{name}: deben ser {QUINI6_NUMBERS} números distintos")
        if any(not QUINI6_MIN <= n <= QUINI6_MAX for n in numbers):
            raise ValueError(
                f"{name}: los números deben estar entre {QUINI6_MIN:02d} y {QUINI6_MAX}"
            )


def _validate_quiniela(results: dict[str, list[int]]) -> None:
    if set(results) != {QUINIELA_KEY}:
        raise ValueError(f"Quiniela requiere únicamente la clave {QUINIELA_KEY!r}")
    numbers = results[QUINIELA_KEY]
    if len(numbers) != QUINIELA_POSITIONS:
        raise ValueError(f"Quiniela requiere {QUINIELA_POSITIONS} premios (posiciones 1 a 20)")
    if any(not 0 <= n <= QUINIELA_MAX for n in numbers):
        raise ValueError(f"Los números de quiniela deben estar entre 0 y {QUINIELA_MAX}")


class ManualDrawInput(BaseModel):
    """Datos tal como los transcribe una persona desde el extracto oficial."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    game: Game
    jurisdiction: str | None = None
    shift: Shift | None = None
    drawn_at: AwareDatetime
    results: dict[str, list[StrictInt]]
    prizes_cents: dict[str, Centavos] = Field(default_factory=dict)
    source_url: str = Field(min_length=1, description="URL o referencia del extracto oficial")

    @field_validator("drawn_at")
    @classmethod
    def _utc(cls, value: datetime) -> datetime:
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def _validate_game_rules(self) -> "ManualDrawInput":
        if self.game is Game.QUINI6:
            _validate_quini6(self.results)
        elif self.game is Game.QUINIELA:
            _validate_quiniela(self.results)
            if not self.jurisdiction or self.shift is None:
                raise ValueError("Quiniela requiere jurisdicción y turno")
        else:
            raise ValueError(f"Carga manual todavía no soportada para {self.game.value}")
        return self

    def canonical_bytes(self) -> bytes:
        """Representación estable (claves ordenadas) usada como payload crudo para el hash."""
        data = self.model_dump(mode="json")
        return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
