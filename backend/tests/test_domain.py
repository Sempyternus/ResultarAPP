from datetime import UTC, datetime

import pytest
from pydantic import TypeAdapter, ValidationError

from resultarapp.domain import (
    BUENOS_AIRES_TZ,
    Centavos,
    Draw,
    Game,
    VerificationStatus,
    hash_payload,
)

PAYLOAD = b"<html>fixture</html>"


def make_draw(**overrides):
    data = {
        "game": Game.QUINI6,
        "drawn_at": datetime(2026, 12, 6, 21, 15, tzinfo=BUENOS_AIRES_TZ),
        "results": {"tradicional": [1, 2, 3, 4, 5, 6]},
        "prizes_cents": {"tradicional_6": 150_000_000_00},
        "source_url": "https://example.invalid/fixture",
        "fetched_at": datetime(2026, 12, 6, 22, 0, tzinfo=UTC),
        "status": VerificationStatus.RAW,
        "payload_hash": hash_payload(PAYLOAD),
    }
    data.update(overrides)
    return Draw(**data)


def test_drawn_at_is_stored_in_utc_and_displayed_in_buenos_aires():
    draw = make_draw()
    assert draw.drawn_at.utcoffset().total_seconds() == 0
    assert draw.drawn_at == datetime(2026, 12, 7, 0, 15, tzinfo=UTC)
    assert draw.drawn_at_local.hour == 21


def test_naive_datetime_is_rejected():
    with pytest.raises(ValidationError):
        make_draw(drawn_at=datetime(2026, 12, 6, 21, 15))


@pytest.mark.parametrize("bad", [12.5, 100.0, True, -1, "100"])
def test_money_rejects_floats_bools_negatives_and_strings(bad):
    with pytest.raises(ValidationError):
        TypeAdapter(Centavos).validate_python(bad)


def test_money_accepts_integer_cents():
    assert TypeAdapter(Centavos).validate_python(123_456) == 123_456


def test_traceability_is_mandatory():
    with pytest.raises(ValidationError):
        make_draw(source_url="")
    with pytest.raises(ValidationError):
        make_draw(payload_hash="no-es-sha256")
    with pytest.raises(ValidationError):
        make_draw(status="otro")


def test_hash_payload_is_deterministic_sha256():
    assert hash_payload(PAYLOAD) == hash_payload(PAYLOAD)
    assert len(hash_payload(PAYLOAD)) == 64
    assert hash_payload(PAYLOAD) != hash_payload(PAYLOAD + b" ")
