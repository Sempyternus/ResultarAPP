"""POST /checks: verifica una jugada contra un sorteo guardado. Solo lectura."""

from datetime import date
from functools import lru_cache
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlmodel import Session

from resultarapp.config import Settings
from resultarapp.db import DrawRepository
from resultarapp.domain import Draw, Game, Shift, VerificationStatus
from resultarapp.verification import (
    Quini6Result,
    Quini6Ticket,
    QuinielaResult,
    QuinielaTicket,
    check_quini6,
    check_quiniela,
)

DISCLAIMER = (
    "Resultado estimado e informativo. No reemplaza el extracto oficial de la lotería, "
    "que prevalece ante cualquier diferencia."
)

router = APIRouter()


@lru_cache
def _engine() -> Engine:
    return create_engine(Settings().database_url())


def get_session():
    with Session(_engine()) as session:
        yield session


class DrawInfo(BaseModel):
    game: Game
    drawn_at: str
    jurisdiction: str | None
    shift: Shift | None
    status: VerificationStatus
    source_url: str


class Quini6Check(BaseModel):
    model_config = ConfigDict(extra="forbid")
    game: Literal["quini6"]
    draw_date: date = Field(description="Fecha del sorteo (hora de Buenos Aires)")
    ticket: Quini6Ticket


class QuinielaCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    game: Literal["quiniela"]
    draw_date: date
    jurisdiction: str = Field(min_length=1)
    shift: Shift
    ticket: QuinielaTicket


CheckRequest = Annotated[Quini6Check | QuinielaCheck, Field(discriminator="game")]


class CheckResponse(BaseModel):
    draw: DrawInfo
    quini6: Quini6Result | None = None
    quiniela: QuinielaResult | None = None
    verified: bool = Field(description="True solo si el sorteo está en estado 'verified'")
    disclaimer: str = DISCLAIMER


def _info(draw: Draw) -> DrawInfo:
    return DrawInfo(
        game=draw.game,
        drawn_at=draw.drawn_at_local.isoformat(),
        jurisdiction=draw.jurisdiction,
        shift=draw.shift,
        status=draw.status,
        source_url=draw.source_url,
    )


@router.post("/checks", response_model=CheckResponse)
def check(
    request: CheckRequest, session: Annotated[Session, Depends(get_session)]
) -> CheckResponse:
    repo = DrawRepository(session)
    if isinstance(request, Quini6Check):
        draw = repo.find_on_date(Game.QUINI6, None, None, request.draw_date)
    else:
        draw = repo.find_on_date(
            Game.QUINIELA, request.jurisdiction, request.shift, request.draw_date
        )
    if draw is None:
        raise HTTPException(status_code=404, detail="No hay un sorteo guardado para esos datos")

    response = CheckResponse(draw=_info(draw), verified=draw.status is VerificationStatus.VERIFIED)
    if isinstance(request, Quini6Check):
        response.quini6 = check_quini6(request.ticket, draw)
    else:
        response.quiniela = check_quiniela(request.ticket, draw)  # sin tabla de pagos: sin monto
    return response
