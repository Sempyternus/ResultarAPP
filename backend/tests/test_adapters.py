import json
import socket
from datetime import UTC, datetime

import pytest
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from resultarapp.adapters import (
    LotteryAdapter,
    ParseError,
    RawCapture,
    all_adapters,
    get_adapter,
    ingest,
    register,
)
from resultarapp.adapters import registry as registry_module
from resultarapp.db import DrawRepository
from resultarapp.domain import Draw, Game, VerificationStatus

# Adaptador de prueba con un payload JSON inventado (NO representa a ninguna lotería real).
SAMPLE = json.dumps({"fecha": "2026-12-06T21:15:00-03:00", "numeros": [3, 9, 12, 20, 33, 41]})


class DummyAdapter(LotteryAdapter):
    name = "dummy"
    game = Game.QUINI6

    def fetch(self) -> RawCapture:
        raise AssertionError("fetch no debe llamarse en tests")

    def parse(self, capture: RawCapture) -> list[Draw]:
        try:
            data = json.loads(capture.payload)
            return [
                Draw(
                    game=self.game,
                    drawn_at=datetime.fromisoformat(data["fecha"]),
                    results={"tradicional": data["numeros"]},
                    source_url=capture.source_url,
                    fetched_at=capture.fetched_at,
                    status=VerificationStatus.RAW,
                    payload_hash=capture.payload_hash,
                )
            ]
        except (ValueError, KeyError) as exc:
            raise ParseError(str(exc)) from exc


@pytest.fixture
def isolated_registry(monkeypatch):
    monkeypatch.setattr(registry_module, "_REGISTRY", {})


@pytest.fixture
def capture():
    return RawCapture(
        payload=SAMPLE.encode(),
        source_url="https://example.invalid/fixture",
        fetched_at=datetime(2026, 12, 7, 1, 0, tzinfo=UTC),
    )


def test_registry_registers_and_rejects_duplicates(isolated_registry):
    register(DummyAdapter)
    assert get_adapter("dummy") is DummyAdapter
    assert "dummy" in all_adapters()
    with pytest.raises(ValueError):
        register(DummyAdapter)
    with pytest.raises(KeyError):
        get_adapter("no_existe")


def test_parse_sets_traceability_from_capture(capture):
    (draw,) = DummyAdapter().parse(capture)
    assert draw.status is VerificationStatus.RAW
    assert draw.payload_hash == capture.payload_hash
    assert draw.source_url == capture.source_url
    assert draw.drawn_at.hour == 0 and draw.drawn_at.day == 7  # 21:15 -03:00 -> UTC


def test_parse_error_on_broken_payload(capture):
    broken = RawCapture(b'{"roto": true}', capture.source_url, capture.fetched_at)
    with pytest.raises(ParseError):
        DummyAdapter().parse(broken)


def test_ingest_saves_once_and_counts_duplicates(capture):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        repo = DrawRepository(session)
        first = ingest(DummyAdapter(), capture, repo)
        second = ingest(DummyAdapter(), capture, repo)
    assert (first.saved, first.duplicates) == (1, 0)
    assert (second.saved, second.duplicates) == (0, 1)


def test_network_guard_blocks_external_hosts():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(RuntimeError, match="Red externa bloqueada"):
            sock.connect(("93.184.216.34", 80))
    finally:
        sock.close()
