"""Prueba contra el PostgreSQL local (5435). Se omite si la base no está disponible.

Todo corre dentro de una transacción que se revierte: no deja datos.
"""

import pytest
from sqlalchemy import create_engine, text
from sqlmodel import Session

from resultarapp.config import Settings
from resultarapp.db import DrawRepository, DuplicateDrawError
from tests.test_repository import make_draw


@pytest.fixture
def pg_repo():
    engine = create_engine(Settings().database_url())
    try:
        connection = engine.connect()
        connection.execute(text("select 1 from draws limit 1"))  # tabla migrada
    except Exception:
        engine.dispose()
        pytest.skip("PostgreSQL local no disponible o sin migrar (alembic upgrade head)")
    connection.rollback()  # cierra la transacción implícita del chequeo
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="rollback_only")
    try:
        yield DrawRepository(session)
    finally:
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def test_postgres_roundtrip_and_duplicate(pg_repo):
    draw = make_draw()
    pg_repo.add(draw)
    assert pg_repo.get(draw.game, draw.jurisdiction, draw.shift, draw.drawn_at) == draw
    with pytest.raises(DuplicateDrawError):
        pg_repo.add(draw)
