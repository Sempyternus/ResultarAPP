from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from resultarapp.api.checks import get_session
from resultarapp.db import DrawRepository
from resultarapp.main import app
from resultarapp.manual import ManualDrawInput, ManualDrawService

QUINI = {
    "game": "quini6",
    "drawn_at": "2026-12-06T21:15:00-03:00",  # 00:15 UTC del 7, pero día 6 en Buenos Aires
    "results": {
        "tradicional": [1, 2, 3, 4, 5, 6],
        "la_segunda": [7, 8, 9, 10, 11, 12],
        "revancha": [13, 14, 15, 16, 17, 18],
        "siempre_sale": [19, 20, 21, 22, 23, 24],
    },
    "prizes_cents": {"tradicional_6": 123_456},
    "source_url": "https://example.invalid/extracto",
}


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)

    def override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override
    with Session(engine) as session:
        service = ManualDrawService(DrawRepository(session), clock=lambda: datetime.now(UTC))
        service.submit(ManualDrawInput.model_validate(QUINI))
    yield TestClient(app)
    app.dependency_overrides.clear()


def quini_request(**overrides):
    body = {"game": "quini6", "draw_date": "2026-12-06", "ticket": {"numbers": [1, 2, 3, 4, 5, 6]}}
    return {**body, **overrides}


def test_check_quini6_by_buenos_aires_date_returns_prize_and_disclaimer(client):
    response = client.post("/checks", json=quini_request())
    assert response.status_code == 200
    body = response.json()
    trad = next(m for m in body["quini6"]["modalities"] if m["modality"] == "tradicional")
    assert trad["wins"] is True and trad["prize_cents"] == 123_456
    assert body["draw"]["status"] == "manual" and body["verified"] is False
    assert body["draw"]["drawn_at"].startswith("2026-12-06T21:15")
    assert "extracto oficial" in body["disclaimer"]


def test_utc_date_does_not_find_the_draw(client):
    # el sorteo es del día 6 en Buenos Aires aunque en UTC ya sea el 7
    assert client.post("/checks", json=quini_request(draw_date="2026-12-07")).status_code == 404


def test_unknown_draw_is_404_and_bad_ticket_is_422(client):
    assert client.post("/checks", json=quini_request(draw_date="2020-01-01")).status_code == 404
    bad = quini_request(ticket={"numbers": [1, 2, 3, 4, 5, 5]})
    assert client.post("/checks", json=bad).status_code == 422
    assert client.post("/checks", json={"game": "otro"}).status_code == 422
    extra = quini_request(extra="x")
    assert client.post("/checks", json=extra).status_code == 422


def test_quiniela_without_stored_draw_is_404_and_validates_input(client):
    body = {
        "game": "quiniela",
        "draw_date": "2026-12-06",
        "jurisdiction": "caba",
        "shift": "nocturna",
        "ticket": {"number": "42", "positions": 5, "bet_cents": 10_000},
    }
    assert client.post("/checks", json=body).status_code == 404
    body["ticket"]["bet_cents"] = 100.5
    assert client.post("/checks", json=body).status_code == 422
