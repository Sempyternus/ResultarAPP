from resultarapp.adapters.base import LotteryAdapter

_REGISTRY: dict[str, type[LotteryAdapter]] = {}


def register(cls: type[LotteryAdapter]) -> type[LotteryAdapter]:
    """Decorador: registra un adaptador por su `name`. Sumar un juego no toca el núcleo."""
    if cls.name in _REGISTRY:
        raise ValueError(f"Ya existe un adaptador registrado con el nombre {cls.name!r}")
    _REGISTRY[cls.name] = cls
    return cls


def get_adapter(name: str) -> type[LotteryAdapter]:
    try:
        return _REGISTRY[name]
    except KeyError:
        raise KeyError(f"Adaptador desconocido: {name!r}") from None


def all_adapters() -> dict[str, type[LotteryAdapter]]:
    return dict(_REGISTRY)
