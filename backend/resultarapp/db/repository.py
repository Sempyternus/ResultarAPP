from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, select

from resultarapp.db.tables import DrawRow, natural_key
from resultarapp.domain import Draw, Game, Shift, VerificationStatus


class DuplicateDrawError(Exception):
    """Ya existe un sorteo con el mismo juego, jurisdicción, turno y fecha."""


class DrawRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, draw: Draw) -> Draw:
        row = DrawRow.from_domain(draw)
        if self._find(row.natural_key) is not None:
            raise DuplicateDrawError(row.natural_key)
        self.session.add(row)
        try:
            self.session.commit()
        except IntegrityError as exc:  # carrera entre dos escritores
            self.session.rollback()
            raise DuplicateDrawError(row.natural_key) from exc
        return row.to_domain()

    def get(
        self, game: Game, jurisdiction: str | None, shift: Shift | None, drawn_at: datetime
    ) -> Draw | None:
        key = natural_key(game.value, jurisdiction, shift.value if shift else None, drawn_at)
        row = self._find(key)
        return row.to_domain() if row else None

    def set_status(
        self,
        game: Game,
        jurisdiction: str | None,
        shift: Shift | None,
        drawn_at: datetime,
        status: VerificationStatus,
    ) -> Draw | None:
        key = natural_key(game.value, jurisdiction, shift.value if shift else None, drawn_at)
        row = self._find(key)
        if row is None:
            return None
        row.status = status.value
        self.session.add(row)
        self.session.commit()
        return row.to_domain()

    def list_recent(self, game: Game | None = None, limit: int = 50) -> list[Draw]:
        stmt = select(DrawRow).order_by(col(DrawRow.drawn_at).desc()).limit(limit)
        if game is not None:
            stmt = stmt.where(DrawRow.game == game.value)
        return [row.to_domain() for row in self.session.exec(stmt)]

    def _find(self, key: str) -> DrawRow | None:
        return self.session.exec(select(DrawRow).where(DrawRow.natural_key == key)).first()
