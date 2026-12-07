from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from resultarapp.domain import Draw, Game, Shift, VerificationStatus, hash_payload
from resultarapp.verification import (
    Quini6Ticket,
    QuinielaTicket,
    check_quini6,
    check_quiniela,
)

BASE = {
    "drawn_at": datetime(2026, 12, 7, 0, 15, tzinfo=UTC),
    "source_url": "https://example.invalid/x",
    "fetched_at": datetime(2026, 12, 7, 1, 0, tzinfo=UTC),
    "status": VerificationStatus.VERIFIED,
    "payload_hash": hash_payload(b"x"),
}


def quini_draw(**results) -> Draw:
    full = {
        "tradicional": [1, 2, 3, 4, 5, 6],
        "la_segunda": [7, 8, 9, 10, 11, 12],
        "revancha": [13, 14, 15, 16, 17, 18],
        "siempre_sale": [19, 20, 21, 22, 23, 24],
        **results,
    }
    prizes = {"tradicional_6": 900_00, "tradicional_5": 50_00, "tradicional_4": 5_00}
    return Draw(game=Game.QUINI6, results=full, prizes_cents=prizes, **BASE)


def by_name(result):
    return {m.modality: m for m in result.modalities}


# --- Quini 6 ----------------------------------------------------------------------------------


def test_quini6_six_hits_in_tradicional_wins_published_prize():
    result = check_quini6(Quini6Ticket(numbers=[6, 5, 4, 3, 2, 1]), quini_draw())
    trad = by_name(result)["tradicional"]
    assert (trad.hits, trad.wins, trad.prize_cents) == (6, True, 900_00)
    assert trad.matched_numbers == [1, 2, 3, 4, 5, 6]


@pytest.mark.parametrize(
    ("ticket", "hits", "wins", "prize"),
    [
        ([1, 2, 3, 4, 5, 40], 5, True, 50_00),
        ([1, 2, 3, 4, 40, 41], 4, True, 5_00),
        ([1, 2, 3, 40, 41, 42], 3, False, None),
        ([40, 41, 42, 43, 44, 45], 0, False, None),
    ],
)
def test_quini6_tradicional_thresholds(ticket, hits, wins, prize):
    trad = by_name(check_quini6(Quini6Ticket(numbers=ticket), quini_draw()))["tradicional"]
    assert (trad.hits, trad.wins, trad.prize_cents) == (hits, wins, prize)


def test_quini6_revancha_only_pays_with_six_and_siempre_sale_is_undetermined():
    five_in_revancha = Quini6Ticket(numbers=[13, 14, 15, 16, 17, 40])
    result = by_name(check_quini6(five_in_revancha, quini_draw()))
    assert result["revancha"].hits == 5 and result["revancha"].wins is False
    partial_ss = Quini6Ticket(numbers=[19, 20, 21, 40, 41, 42])
    assert by_name(check_quini6(partial_ss, quini_draw()))["siempre_sale"].wins is None


def test_quini6_prize_is_none_when_draw_has_no_published_amount():
    draw = quini_draw()
    draw = draw.model_copy(update={"prizes_cents": {}})
    trad = by_name(check_quini6(Quini6Ticket(numbers=[1, 2, 3, 4, 5, 6]), draw))["tradicional"]
    assert trad.wins is True and trad.prize_cents is None


@pytest.mark.parametrize(
    "bad",
    [[1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 5], [-1, 1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 46],
     [1, 2, 3, 4, 5, 6.0], [1, 2, 3, 4, 5, True], ["1", 2, 3, 4, 5, 6]],
)  # fmt: skip
def test_quini6_ticket_rejects_invalid_numbers(bad):
    with pytest.raises(ValidationError):
        Quini6Ticket(numbers=bad)


def test_quini6_rejects_a_quiniela_draw():
    draw = Draw(game=Game.QUINIELA, jurisdiction="caba", shift=Shift.NOCTURNA,
                results={"principal": list(range(20))}, **BASE)  # fmt: skip
    with pytest.raises(ValueError):
        check_quini6(Quini6Ticket(numbers=[1, 2, 3, 4, 5, 6]), draw)


# --- Quiniela ---------------------------------------------------------------------------------


def quiniela_draw(numbers) -> Draw:
    return Draw(game=Game.QUINIELA, jurisdiction="caba", shift=Shift.NOCTURNA,
                results={"principal": numbers}, **BASE)  # fmt: skip


DRAWN = [1234, 5678, 42, 9999, 1042, *range(100, 115)]  # 20 premios


def test_quiniela_cabeza_matches_last_digits():
    ticket = QuinielaTicket(number="34", positions=1, bet_cents=100_00)
    result = check_quiniela(ticket, quiniela_draw(DRAWN))
    assert result.won and [h.position for h in result.hits] == [1]
    assert result.estimated_prize_cents is None  # sin tabla de pagos no se inventa un monto


def test_quiniela_leading_zeros_matter():
    draw = quiniela_draw(DRAWN)  # posición 3 = 0042
    assert check_quiniela(QuinielaTicket(number="042", positions=5, bet_cents=1), draw).won
    assert check_quiniela(QuinielaTicket(number="42", positions=5, bet_cents=1), draw).hits
    assert check_quiniela(QuinielaTicket(number="0042", positions=5, bet_cents=1), draw).won
    # "42" (2 cifras) y "042" (3 cifras) son jugadas distintas; "7042" no coincide con 0042
    assert not check_quiniela(QuinielaTicket(number="7042", positions=5, bet_cents=1), draw).won


def test_quiniela_range_limits_positions():
    draw = quiniela_draw(DRAWN)  # 1042 está en la posición 5, 0042 en la 3
    hits_5 = check_quiniela(QuinielaTicket(number="42", positions=5, bet_cents=1), draw).hits
    assert [h.position for h in hits_5] == [3, 5]
    hits_1 = check_quiniela(QuinielaTicket(number="42", positions=1, bet_cents=1), draw).hits
    assert hits_1 == []


def test_quiniela_prize_uses_integer_math_only_with_explicit_table():
    draw = quiniela_draw(DRAWN)
    ticket = QuinielaTicket(number="42", positions=5, bet_cents=101)
    table = {(2, 5): (70, 3)}  # tabla ficticia de prueba
    prize = check_quiniela(ticket, draw, table).estimated_prize_cents
    assert prize == 101 * 70 * 2 // 3 and isinstance(prize, int)
    assert check_quiniela(ticket, draw, {(3, 5): (1, 1)}).estimated_prize_cents is None


@pytest.mark.parametrize(
    "kwargs",
    [
        {"number": "", "positions": 1, "bet_cents": 100},
        {"number": "12345", "positions": 1, "bet_cents": 100},
        {"number": "１２", "positions": 1, "bet_cents": 100},  # dígitos Unicode de ancho completo
        {"number": "-1", "positions": 1, "bet_cents": 100},
        {"number": "12", "positions": 3, "bet_cents": 100},
        {"number": "12", "positions": 1, "bet_cents": 0},
        {"number": "12", "positions": 1, "bet_cents": -5},
        {"number": "12", "positions": 1, "bet_cents": 10.5},
        {"number": "12", "positions": 1, "bet_cents": 10**13},
    ],
)
def test_quiniela_ticket_rejects_invalid_input(kwargs):
    with pytest.raises(ValidationError):
        QuinielaTicket(**kwargs)
