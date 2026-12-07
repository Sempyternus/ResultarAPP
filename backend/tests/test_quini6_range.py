"""Quini 6 se juega con números del 00 al 45 (reglamento oficial citado por Lotería de Río Negro).

Reproduce el hallazgo de la Sesión 6: el código aceptaba 1..46 y rechazaba el 00.
"""

import pytest
from pydantic import ValidationError

from resultarapp.manual import ManualDrawInput
from resultarapp.verification import Quini6Ticket

RESULTS = {
    "tradicional": [0, 1, 2, 3, 4, 5],
    "la_segunda": [6, 7, 8, 9, 10, 11],
    "revancha": [12, 13, 14, 15, 16, 17],
    "siempre_sale": [40, 41, 42, 43, 44, 45],
}


def manual(results):
    return ManualDrawInput.model_validate(
        {
            "game": "quini6",
            "drawn_at": "2026-12-06T21:15:00-03:00",
            "results": results,
            "source_url": "https://example.invalid/x",
        }
    )


def test_manual_accepts_zero_and_forty_five():
    assert manual(RESULTS)


@pytest.mark.parametrize("bad", [-1, 46])
def test_manual_rejects_outside_00_45(bad):
    with pytest.raises(ValidationError):
        manual({**RESULTS, "tradicional": [bad, 1, 2, 3, 4, 5]})


def test_ticket_accepts_zero_and_forty_five_and_rejects_forty_six():
    assert Quini6Ticket(numbers=[0, 1, 2, 3, 4, 45]).numbers == [0, 1, 2, 3, 4, 45]
    with pytest.raises(ValidationError):
        Quini6Ticket(numbers=[1, 2, 3, 4, 5, 46])
    with pytest.raises(ValidationError):
        Quini6Ticket(numbers=[-1, 1, 2, 3, 4, 5])
