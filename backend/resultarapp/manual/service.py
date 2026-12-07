from collections.abc import Callable
from datetime import UTC, datetime

from resultarapp.db import DrawRepository
from resultarapp.domain import Draw, VerificationStatus, hash_payload
from resultarapp.manual.models import ManualDrawInput


class ManualEntryError(Exception):
    """Base de los errores de carga manual."""


class DrawNotFoundError(ManualEntryError):
    """No hay una carga previa para confirmar."""


class AlreadyVerifiedError(ManualEntryError):
    """El sorteo ya fue verificado."""


class ConfirmationMismatchError(ManualEntryError):
    """La segunda carga no coincide con la primera; no se cambia nada."""

    def __init__(self, fields: list[str]) -> None:
        super().__init__(f"La confirmación no coincide en: {', '.join(fields)}")
        self.fields = fields


class ManualDrawService:
    """Flujo de dos controles: `submit` guarda como `manual`; `confirm` exige una segunda carga
    idéntica en resultados y premios y recién ahí pasa a `verified`."""

    def __init__(
        self, repo: DrawRepository, clock: Callable[[], datetime] = lambda: datetime.now(UTC)
    ) -> None:
        self.repo = repo
        self.clock = clock

    def submit(self, data: ManualDrawInput) -> Draw:
        draw = Draw(
            game=data.game,
            jurisdiction=data.jurisdiction,
            shift=data.shift,
            drawn_at=data.drawn_at,
            results=data.results,
            prizes_cents=data.prizes_cents,
            source_url=data.source_url,
            fetched_at=self.clock(),
            status=VerificationStatus.MANUAL,
            payload_hash=hash_payload(data.canonical_bytes()),
        )
        return self.repo.add(draw)  # DuplicateDrawError si ya existe

    def confirm(self, data: ManualDrawInput) -> Draw:
        stored = self.repo.get(data.game, data.jurisdiction, data.shift, data.drawn_at)
        if stored is None:
            raise DrawNotFoundError("No existe una carga manual previa para ese sorteo")
        if stored.status is VerificationStatus.VERIFIED:
            raise AlreadyVerifiedError("El sorteo ya está verificado")
        if stored.status is not VerificationStatus.MANUAL:
            raise ManualEntryError(f"Solo se confirman cargas manuales (estado: {stored.status})")

        mismatches = [
            field
            for field, same in (
                ("results", stored.results == data.results),
                ("prizes_cents", stored.prizes_cents == data.prizes_cents),
            )
            if not same
        ]
        if mismatches:
            raise ConfirmationMismatchError(mismatches)

        updated = self.repo.set_status(
            data.game, data.jurisdiction, data.shift, data.drawn_at, VerificationStatus.VERIFIED
        )
        assert updated is not None
        return updated
