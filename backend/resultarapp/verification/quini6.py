"""Verificación de una jugada de Quini 6 contra un sorteo guardado (BR-010 a BR-016).

Devuelve aciertos por modalidad. El monto es el premio por ganador PUBLICADO en el sorteo
(`prizes_cents["<modalidad>_<aciertos>"]`), nunca un cálculo propio.
"""

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

from resultarapp.domain import Draw, Game
from resultarapp.manual.models import QUINI6_MAX, QUINI6_MIN, QUINI6_MODALITIES, QUINI6_NUMBERS

# Aciertos que dan premio por modalidad (BR-011..BR-013), confirmados con el reglamento oficial.
WINNING_HITS: dict[str, frozenset[int]] = {
    "tradicional": frozenset({4, 5, 6}),
    "la_segunda": frozenset({4, 5, 6}),
    "revancha": frozenset({6}),
}


class Quini6Ticket(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    numbers: list[StrictInt] = Field(description="6 números distintos entre 00 y 45")

    @field_validator("numbers")
    @classmethod
    def _check(cls, numbers: list[int]) -> list[int]:
        if len(numbers) != QUINI6_NUMBERS or len(set(numbers)) != QUINI6_NUMBERS:
            raise ValueError(f"Deben ser {QUINI6_NUMBERS} números distintos")
        if any(not QUINI6_MIN <= n <= QUINI6_MAX for n in numbers):
            raise ValueError(f"Los números deben estar entre {QUINI6_MIN:02d} y {QUINI6_MAX}")
        return sorted(numbers)


class ModalityResult(BaseModel):
    modality: str
    hits: int
    matched_numbers: list[int]
    # True/False si la regla lo determina; None si depende de otros ganadores (Siempre Sale).
    wins: bool | None
    prize_cents: int | None = None


class Quini6Result(BaseModel):
    game: Game = Game.QUINI6
    modalities: list[ModalityResult]


def check_quini6(ticket: Quini6Ticket, draw: Draw) -> Quini6Result:
    if draw.game is not Game.QUINI6:
        raise ValueError("El sorteo no es de Quini 6")
    mine = set(ticket.numbers)
    results = []
    for modality in QUINI6_MODALITIES:
        matched = sorted(mine & set(draw.results[modality]))
        hits = len(matched)
        if modality in WINNING_HITS:
            wins: bool | None = hits in WINNING_HITS[modality]
        else:  # siempre_sale: con 6 gana seguro; con menos depende de los demás jugadores
            wins = True if hits == QUINI6_NUMBERS else None
        prize = draw.prizes_cents.get(f"{modality}_{hits}") if wins else None
        results.append(
            ModalityResult(
                modality=modality, hits=hits, matched_numbers=matched, wins=wins, prize_cents=prize
            )
        )
    return Quini6Result(modalities=results)
