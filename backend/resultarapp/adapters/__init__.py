from resultarapp.adapters.base import LotteryAdapter, ParseError, RawCapture
from resultarapp.adapters.ingest import IngestResult, ingest
from resultarapp.adapters.registry import all_adapters, get_adapter, register

__all__ = [
    "IngestResult",
    "LotteryAdapter",
    "ParseError",
    "RawCapture",
    "all_adapters",
    "get_adapter",
    "ingest",
    "register",
]
