"""Detector de alarmas y regla simple: negaciones, sinónimos, mayúsculas, vacíos."""
import pytest

from src import regla_simple
from src.alarmas import detectar, normalizar


def urg(texto):
    """Piso del detector: Duda -> Revisión humana; sin señales -> Regular."""
    senales = detectar(texto)
    if not senales:
        return "Regular"
    return {"Urgente": "Urgente", "Duda": "Revisión humana", "Preferente": "Preferente"}[senales[0].nivel]


def test_normalizar_preserva_largo():
    t = "Ánimo BAJO, ñandú y pérdida"
    assert len(normalizar(t)) == len(t) and normalizar(t) == "animo bajo, nandu y perdida"


@pytest.mark.parametrize("texto,esperado", [
    # Negaciones: no cuentan como alarma (guía)
    ("Sin dolor de pecho ni falta de aire; control de rutina.", "Regular"),
    ("Hipertensión bien controlada, sin dolor torácico ni palpitaciones.", "Regular"),
    ("Estrés laboral leve, sin ideas de hacerse daño.", "Regular"),
    ("Palpitaciones frecuentes, sin desmayos.", "Preferente"),
    ("Reflujo que mejora con dieta, sin vómitos ni baja de peso.", "Regular"),
    # La negación NO debe tragarse un síntoma afirmado más adelante (error peligroso)
    ("Paciente sin antecedentes con dolor torácico opresivo y sudoración.", "Urgente"),
    ("Sin fiebre, presenta desmayo con palpitaciones.", "Urgente"),
    ("No fuma. Dolor de pecho opresivo en reposo.", "Urgente"),
    # Urgentes sin la palabra típica de la guía
    ("Heces negras desde ayer, hemoglobina baja.", "Urgente"),
    ("Debilidad en las piernas e incontinencia de orina desde anoche.", "Urgente"),
    ("Exantema extenso con fiebre y lesiones en los labios.", "Urgente"),
    ("Dice que quiere matarse y tiene un plan.", "Urgente"),
    ("Fractura abierta de antebrazo.", "Urgente"),
    # Piezas sueltas de un cuadro urgente -> revisión humana
    ("Síncope ayer en la casa, ya recuperado.", "Revisión humana"),
    ("Dolor de pecho ocasional al subir escaleras.", "Revisión humana"),
    ("Ideas de quitarse la vida desde hace una semana.", "Revisión humana"),
    # Mayúsculas y tildes faltantes
    ("DOLOR TORACICO OPRESIVO CON SUDORACION.", "Urgente"),
    # Sin señales
    ("Control anual de colesterol, sin síntomas.", "Regular"),
    ("", "Regular"),
])
def test_urgencia_detector(texto, esperado):
    assert urg(texto) == esperado


def test_citas_son_textuales_y_palabras_completas():
    t = "Desmayo súbito esta mañana con palpitaciones intensas."
    for s in detectar(t):
        assert s.cita in t
        assert not t[t.index(s.cita) + len(s.cita):][:1].isalnum()


def test_regla_simple_es_ingenua_con_negaciones():
    # Es la línea base: cae en la trampa de la negación (por diseño) y no conoce sinónimos.
    assert regla_simple.clasificar("Sin dolor de pecho ni falta de aire.")["urgencia"] == "Urgente"
    assert regla_simple.clasificar("Dolor torácico opresivo con sudoración.")["urgencia"] == "Regular"


@pytest.mark.parametrize("texto", ["", "   ", "Derivación desde atención primaria.", "xyz"])
def test_regla_simple_textos_vacios_o_sin_datos(texto):
    r = regla_simple.clasificar(texto)
    assert r["especialidad"] == "Otra" and r["urgencia"] == "Regular"
    assert len(r["explicacion"].split()) <= 30
