"""CA2 (capa de ocultamiento) + casos borde de datos personales."""
from pathlib import Path

import pandas as pd
import pytest

from src.pii import dv_rut, ocultar, verificar_sin_fuga

DATA = Path(__file__).resolve().parents[1] / "data"

# Oráculo independiente del regex: valores leídos a mano de los 10 textos del paquete.
CASOS_PAQUETE = {
    "DER-014": ["+56 9 5550 1506", "Catalina Muñoz Ortiz"],
    "DER-015": ["11.056.776-7"],
    "DER-018": ["17.280.963-7"],
    "DER-036": ["isidora.93@correo-ficticio.cl"],
    "DER-042": ["+56 9 5550 2478", "Valentina Soto Rivas"],
    "DER-096": ["tomas.92@correo-ficticio.cl"],
    "DER-100": ["+56 9 5550 3612"],
    "DER-103": ["+56 9 5550 1847"],
    "DER-114": ["+56 9 5550 3295"],
    "DER-119": ["benjamin.65@correo-ficticio.cl"],
}


@pytest.fixture(scope="module")
def textos():
    return pd.read_csv(DATA / "derivaciones.csv").set_index("derivacion_id")["texto"]


@pytest.mark.parametrize("did,valores", CASOS_PAQUETE.items())
def test_ca2_paquete_sin_datos_personales(textos, did, valores):
    limpio, hallazgos = ocultar(textos[did])
    for v in valores:
        assert v not in limpio
    verificar_sin_fuga(valores, limpio)
    assert hallazgos


def test_solo_10_textos_tienen_datos_personales(textos):
    con_pii = {did for did, t in textos.items() if ocultar(t)[1]}
    assert con_pii == set(CASOS_PAQUETE)  # tampoco hay falsos positivos que borren datos clínicos


@pytest.mark.parametrize("texto,valor", [
    ("RUT 11056776-7.", "11056776-7"),                 # sin puntos
    ("rut: 9.876.543-K", "9.876.543-K"),               # DV K
    ("RUT 12.345.678-5", "12.345.678-5"),              # DV válido
    ("RUT 123456785", "123456785"),                    # sin guion, rotulado
    ("llamar al +56912345678 hoy", "+56912345678"),
    ("cel 9 8765 4321", "9 8765 4321"),
    ("fijo +56 2 2345 6789", "+56 2 2345 6789"),
    ("escribir a ana.perez+cita@mail.cl.", "ana.perez+cita@mail.cl"),
    ("Sra. María José Pérez consulta", "María José Pérez"),
    ("PACIENTE: Paciente Juan Soto", "Juan Soto"),
])
def test_formatos_variados(texto, valor):
    limpio, _ = ocultar(texto)
    assert valor not in limpio


def test_dv_no_decide_el_ocultamiento():
    assert not dv_rut("11.056.776-7") and dv_rut("12.345.678-5")
    for rut in ("11.056.776-7", "12.345.678-5"):
        assert "[RUT]" in ocultar(f"RUT {rut}")[0]


def test_no_toca_datos_clinicos():
    t = "Dolor de pecho hace 3 semanas, PA 160/100, 65 años, control en 2026. Paciente en control."
    assert ocultar(t) == (t, [])


def test_vacio_y_no_texto():
    assert ocultar("") == ("", [])
    assert ocultar(None) == ("", [])


def test_verificador_detecta_fuga_con_otro_formato():
    with pytest.raises(ValueError):
        verificar_sin_fuga(["+56 9 5550 1506"], "contacto 56955501506")
