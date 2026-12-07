"""Tabla de sorteos. Importes en centavos enteros; fechas en UTC."""

from datetime import UTC, datetime

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, SQLModel

from resultarapp.domain import Draw, Game, Shift, VerificationStatus


def natural_key(game: str, jurisdiction: str | None, shift: str | None, drawn_at: datetime) -> str:
    """Identifica un sorteo: juego + jurisdicción + turno + instante UTC."""
    return "|".join([game, jurisdiction or "", shift or "", drawn_at.astimezone(UTC).isoformat()])


def _as_utc(value: datetime) -> datetime:
    # SQLite devuelve fechas sin zona; las guardamos siempre en UTC.
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


class DrawRow(SQLModel, table=True):
    __tablename__ = "draws"

    id: int | None = Field(default=None, primary_key=True)
    natural_key: str = Field(index=True, unique=True)
    game: str = Field(index=True)
    jurisdiction: str | None = Field(default=None, index=True)
    shift: str | None = None
    drawn_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    results: dict = Field(sa_column=Column(JSON, nullable=False))
    prizes_cents: dict = Field(sa_column=Column(JSON, nullable=False))
    source_url: str
    fetched_at: datetime = Field(sa_column=Column(DateTime(timezone=True), nullable=False))
    status: str
    payload_hash: str = Field(max_length=64)

    @classmethod
    def from_domain(cls, draw: Draw) -> "DrawRow":
        return cls(
            natural_key=natural_key(draw.game, draw.jurisdiction, draw.shift, draw.drawn_at),
            game=draw.game.value,
            jurisdiction=draw.jurisdiction,
            shift=draw.shift.value if draw.shift else None,
            drawn_at=draw.drawn_at,
            results=draw.results,
            prizes_cents=draw.prizes_cents,
            source_url=draw.source_url,
            fetched_at=draw.fetched_at,
            status=draw.status.value,
            payload_hash=draw.payload_hash,
        )

    def to_domain(self) -> Draw:
        return Draw(
            game=Game(self.game),
            jurisdiction=self.jurisdiction,
            shift=Shift(self.shift) if self.shift else None,
            drawn_at=_as_utc(self.drawn_at),
            results=self.results,
            prizes_cents=self.prizes_cents,
            source_url=self.source_url,
            fetched_at=_as_utc(self.fetched_at),
            status=VerificationStatus(self.status),
            payload_hash=self.payload_hash,
        )
