"""Verificación de una jugada de Quiniela (BR-020 a BR-027).

Acierto: las últimas N cifras del número jugado coinciden con las últimas N cifras del número
sorteado en alguna posición 1..rango. El premio estimado SOLO se calcula si se entrega una tabla
de pagos; no hay valores por defecto hasta confirmar los multiplicadores oficiales (BR-025 🔎).
"""

from collections.abc import Mapping
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from resultarapp.domain import Centavos, Draw, Game
from resultarapp.manual.models import QUINIELA_KEY

MAX_BET_CENTS = 10**12  # tope defensivo (10 mil millones de pesos)

# (cifras, rango) -> (numerador, denominador): premio por acierto = apuesta * num // den
PayoutTable = Mapping[tuple[int, int], tuple[int, int]]


class QuinielaTicket(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    number: str = Field(pattern=r"^[0-9]{1,4}$", description="1 a 4 cifras; conserva ceros")
    positions: Literal[1, 5, 10, 20] = Field(description="1 = a la cabeza; 5, 10 o 20 premios")
    bet_cents: Centavos = Field(gt=0, le=MAX_BET_CENTS)

    @property
    def digits(self) -> int:
        return len(self.number)


class QuinielaHit(BaseModel):
    position: int
    drawn_number: str


class QuinielaResult(BaseModel):
    game: Game = Game.QUINIELA
    hits: list[QuinielaHit]
    won: bool
    estimated_prize_cents: int | None = None  # None si no hay tabla de pagos confiable


def check_quiniela(
    ticket: QuinielaTicket, draw: Draw, payouts: PayoutTable | None = None
) -> QuinielaResult:
    if draw.game is not Game.QUINIELA:
        raise ValueError("El sorteo no es de Quiniela")
    drawn = draw.results[QUINIELA_KEY]
    hits = []
    for index, value in enumerate(drawn[: ticket.positions], start=1):
        text = f"{value:04d}"
        if text[-ticket.digits :] == ticket.number:
            hits.append(QuinielaHit(position=index, drawn_number=text))

    prize = None
    if payouts is not None and (ticket.digits, ticket.positions) in payouts:
        num, den = payouts[(ticket.digits, ticket.positions)]
        prize = ticket.bet_cents * num * len(hits) // den  # entero, redondeo hacia abajo
    return QuinielaResult(hits=hits, won=bool(hits), estimated_prize_cents=prize)
