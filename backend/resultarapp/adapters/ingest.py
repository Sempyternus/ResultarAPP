from dataclasses import dataclass

from resultarapp.adapters.base import LotteryAdapter, RawCapture
from resultarapp.db import DrawRepository, DuplicateDrawError


@dataclass(frozen=True)
class IngestResult:
    saved: int
    duplicates: int


def ingest(adapter: LotteryAdapter, capture: RawCapture, repo: DrawRepository) -> IngestResult:
    """Parsea una captura y guarda los sorteos nuevos; los repetidos se cuentan y se omiten."""
    saved = duplicates = 0
    for draw in adapter.parse(capture):
        try:
            repo.add(draw)
            saved += 1
        except DuplicateDrawError:
            duplicates += 1
    return IngestResult(saved=saved, duplicates=duplicates)
