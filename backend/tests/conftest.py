"""Guardia: los tests NO pueden salir a internet (solo a localhost, p. ej. el Postgres propio)."""

import socket

import pytest

_LOCAL = {"127.0.0.1", "::1", "localhost"}
_real_connect = socket.socket.connect


@pytest.fixture(autouse=True)
def _block_external_network(monkeypatch):
    def guarded(self, address, *args, **kwargs):
        host = address[0] if isinstance(address, tuple) else address
        is_unix = self.family == getattr(socket, "AF_UNIX", None)  # AF_UNIX no existe en Windows
        if not is_unix and str(host) not in _LOCAL:
            raise RuntimeError(f"Red externa bloqueada en tests: {host}")
        return _real_connect(self, address, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", guarded)
