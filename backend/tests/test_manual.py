import json
from contextlib import contextmanager
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from resultarapp.db import DrawRepository, DuplicateDrawError
from resultarapp.domain import VerificationStatus, hash_payload
from resultarapp.manual import (
    AlreadyVerifiedError,
    ConfirmationMismatchError,
    DrawNotFoundError,
    ManualDrawInput,
    ManualDrawService,
)
from resultarapp.manual.cli import main as cli_main

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=UTC)

QUINI6 = {
    "game": "quini6",
    "drawn_at": "2026-12-06T21:15:00-03:00",
    "results": {
        "tradicional": [1, 2, 3, 4, 5, 6],
        "la_segunda": [7, 8, 9, 10, 11, 12],
        "revancha": [13, 14, 15, 16, 17, 18],
        "siempre_sale": [19, 20, 21, 22, 23, 24],
    },
    "prizes_cents": {"tradicional_6": 100_000_000},
    "source_url": "https://example.invalid/extracto",
}


def quini6(**overrides) -> ManualDrawInput:
    return ManualDrawInput.model_validate({**QUINI6, **overrides})


@pytest.fixture
def engine():
    eng = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(eng)
    return eng


@pytest.fixture
def service(engine):
    with Session(engine) as session:
        yield ManualDrawService(DrawRepository(session), clock=lambda: NOW)


# --- validaciones -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_numbers",
    [
        [1, 2, 3, 4, 5],
        [1, 2, 3, 4, 5, 6, 7],
        [1, 1, 2, 3, 4, 5],
        [-1, 1, 2, 3, 4, 5],
        [1, 2, 3, 4, 5, 46],
    ],
)
def test_quini6_rejects_wrong_count_duplicates_and_out_of_range(bad_numbers):
    results = {**QUINI6["results"], "tradicional": bad_numbers}
    with pytest.raises(ValidationError):
        quini6(results=results)


def test_quini6_rejects_missing_or_unknown_modality():
    missing = {k: v for k, v in QUINI6["results"].items() if k != "revancha"}
    with pytest.raises(ValidationError):
        quini6(results=missing)
    with pytest.raises(ValidationError):
        quini6(results={**QUINI6["results"], "inventada": [1, 2, 3, 4, 5, 6]})


def test_naive_date_float_money_and_extra_fields_are_rejected():
    with pytest.raises(ValidationError):
        quini6(drawn_at="2026-12-06T21:15:00")
    with pytest.raises(ValidationError):
        quini6(prizes_cents={"tradicional_6": 1000.5})
    with pytest.raises(ValidationError):
        quini6(campo_extra="x")


def test_quiniela_needs_20_numbers_jurisdiction_and_shift():
    base = {
        "game": "quiniela",
        "jurisdiction": "caba",
        "shift": "nocturna",
        "drawn_at": "2026-12-06T21:00:00-03:00",
        "results": {"principal": list(range(20))},
        "source_url": "https://example.invalid/q",
    }
    assert ManualDrawInput.model_validate(base)
    for change in (
        {"results": {"principal": list(range(19))}},
        {"results": {"principal": [*range(19), 10_000]}},
        {"jurisdiction": None},
        {"shift": None},
    ):
        with pytest.raises(ValidationError):
            ManualDrawInput.model_validate({**base, **change})


def test_unsupported_game_is_rejected():
    with pytest.raises(ValidationError):
        ManualDrawInput.model_validate({**QUINI6, "game": "telekino"})


# --- flujo de dos controles -------------------------------------------------------------------


def test_submit_saves_as_manual_with_traceability(service):
    data = quini6()
    draw = service.submit(data)
    assert draw.status is VerificationStatus.MANUAL
    assert draw.fetched_at == NOW
    assert draw.payload_hash == hash_payload(data.canonical_bytes())
    assert draw.drawn_at == datetime(2026, 12, 7, 0, 15, tzinfo=UTC)


def test_canonical_hash_is_stable_across_key_order():
    reordered = {k: QUINI6[k] for k in reversed(list(QUINI6))}
    assert quini6().canonical_bytes() == ManualDrawInput.model_validate(reordered).canonical_bytes()


def test_duplicate_submit_is_rejected(service):
    service.submit(quini6())
    with pytest.raises(DuplicateDrawError):
        service.submit(quini6())


def test_confirm_with_matching_second_entry_marks_verified(service):
    service.submit(quini6())
    assert service.confirm(quini6()).status is VerificationStatus.VERIFIED


def test_confirm_with_different_numbers_is_rejected_and_changes_nothing(service):
    service.submit(quini6())
    other = {**QUINI6["results"], "revancha": [13, 14, 15, 16, 17, 19]}
    with pytest.raises(ConfirmationMismatchError) as err:
        service.confirm(quini6(results=other))
    assert err.value.fields == ["results"]
    stored = service.repo.get(quini6().game, None, None, quini6().drawn_at)
    assert stored.status is VerificationStatus.MANUAL


def test_confirm_with_different_prize_is_rejected(service):
    service.submit(quini6())
    with pytest.raises(ConfirmationMismatchError) as err:
        service.confirm(quini6(prizes_cents={"tradicional_6": 100_000_001}))
    assert err.value.fields == ["prizes_cents"]


def test_confirm_without_previous_entry_and_double_confirm(service):
    with pytest.raises(DrawNotFoundError):
        service.confirm(quini6())
    service.submit(quini6())
    service.confirm(quini6())
    with pytest.raises(AlreadyVerifiedError):
        service.confirm(quini6())


# --- CLI --------------------------------------------------------------------------------------


def test_cli_submit_confirm_and_errors(engine, tmp_path, capsys):
    @contextmanager
    def factory():
        with Session(engine) as session:
            yield session

    file = tmp_path / "quini.json"
    file.write_text(json.dumps(QUINI6), encoding="utf-8")

    assert cli_main(["submit", str(file)], factory) == 0
    assert "manual" in capsys.readouterr().out
    assert cli_main(["submit", str(file)], factory) == 1  # duplicado
    assert cli_main(["confirm", str(file)], factory) == 0
    assert "verified" in capsys.readouterr().out

    bad = tmp_path / "bad.json"
    bad.write_text('{"game": "quini6"}', encoding="utf-8")
    assert cli_main(["submit", str(bad)], factory) == 2
    assert cli_main(["submit", str(tmp_path / "no_existe.json")], factory) == 2
