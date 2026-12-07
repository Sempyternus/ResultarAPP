"""Tests del repositorio contra SQLite en memoria (offline, sin Postgres)."""

from datetime import UTC, datetime

import pytest
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from resultarapp.db import DrawRepository, DuplicateDrawError
from resultarapp.domain import Draw, Game, Shift, VerificationStatus, hash_payload


@pytest.fixture
def repo():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield DrawRepository(session)


def make_draw(**overrides) -> Draw:
    data = {
        "game": Game.QUINIELA,
        "jurisdiction": "caba",
        "shift": Shift.NOCTURNA,
        "drawn_at": datetime(2026, 12, 6, 23, 0, tzinfo=UTC),
        "results": {"principal": list(range(20))},
        "prizes_cents": {"cabeza_4_cifras": 35_000_000_000},
        "source_url": "https://example.invalid/fixture",
        "fetched_at": datetime(2026, 12, 7, 0, 5, tzinfo=UTC),
        "status": VerificationStatus.RAW,
        "payload_hash": hash_payload(b"fixture"),
    }
    data.update(overrides)
    return Draw(**data)


def test_add_and_get_roundtrip_keeps_cents_utc_and_traceability(repo):
    draw = make_draw()
    repo.add(draw)
    got = repo.get(draw.game, draw.jurisdiction, draw.shift, draw.drawn_at)
    assert got == draw
    assert got.prizes_cents["cabeza_4_cifras"] == 35_000_000_000
    assert got.drawn_at.utcoffset().total_seconds() == 0


def test_duplicate_draw_is_rejected(repo):
    repo.add(make_draw())
    with pytest.raises(DuplicateDrawError):
        repo.add(make_draw(source_url="https://example.invalid/otra"))


def test_same_time_different_shift_or_jurisdiction_are_distinct(repo):
    repo.add(make_draw())
    repo.add(make_draw(shift=Shift.VESPERTINA))
    repo.add(make_draw(jurisdiction="santa_fe"))
    assert len(repo.list_recent()) == 3


def test_list_recent_filters_by_game_and_orders_newest_first(repo):
    repo.add(make_draw(drawn_at=datetime(2026, 12, 5, 23, 0, tzinfo=UTC)))
    repo.add(make_draw(drawn_at=datetime(2026, 12, 6, 23, 0, tzinfo=UTC)))
    repo.add(
        make_draw(game=Game.QUINI6, jurisdiction=None, shift=None, results={"tradicional": [1]})
    )
    quiniela = repo.list_recent(game=Game.QUINIELA)
    assert [d.drawn_at.day for d in quiniela] == [6, 5]
    assert len(repo.list_recent(game=Game.QUINI6)) == 1
    assert repo.get(Game.QUINIELA, "caba", Shift.PREVIA, datetime(2026, 1, 1, tzinfo=UTC)) is None
