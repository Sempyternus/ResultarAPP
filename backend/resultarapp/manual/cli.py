"""CLI de carga manual: `python -m resultarapp.manual.cli submit|confirm archivo.json`.

Usa el PostgreSQL local configurado en `.env`. No hay API de escritura pública a propósito.
"""

import argparse
import sys
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlmodel import Session

from resultarapp.config import Settings
from resultarapp.db import DrawRepository, DuplicateDrawError
from resultarapp.manual import ManualDrawInput, ManualDrawService, ManualEntryError

SessionFactory = Callable[[], AbstractContextManager[Session]]


def _default_session() -> AbstractContextManager[Session]:
    return Session(create_engine(Settings().database_url()))


def main(argv: list[str] | None = None, session_factory: SessionFactory = _default_session) -> int:
    parser = argparse.ArgumentParser(
        prog="resultarapp.manual.cli",
        description="Carga manual de sorteos desde el extracto oficial (dos controles).",
    )
    parser.add_argument("action", choices=["submit", "confirm"])
    parser.add_argument("file", type=Path, help="JSON con los datos del sorteo")
    args = parser.parse_args(argv)

    try:
        data = ManualDrawInput.model_validate_json(args.file.read_text(encoding="utf-8"))
    except (OSError, ValidationError) as exc:
        print(f"Entrada inválida: {exc}", file=sys.stderr)
        return 2

    with session_factory() as session:
        service = ManualDrawService(DrawRepository(session))
        try:
            draw = service.submit(data) if args.action == "submit" else service.confirm(data)
        except (ManualEntryError, DuplicateDrawError) as exc:
            print(f"No se pudo: {exc}", file=sys.stderr)
            return 1
    print(f"OK: {draw.game.value} {draw.drawn_at.isoformat()} -> estado {draw.status.value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
