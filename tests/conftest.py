import pytest


@pytest.fixture(autouse=True)
def sin_servidor_local(monkeypatch):
    """Las pruebas nunca consultan un modelo local real: el puerto 9 de este equipo no responde."""
    monkeypatch.setenv("DERIVACIONES_LOCAL_URL", "http://127.0.0.1:9/v1")
