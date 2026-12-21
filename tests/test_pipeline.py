"""CA1–CA4 de punta a punta, sin red: el LLM se reemplaza por dobles de prueba."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src import llm, pipeline
from tests.test_pii import CASOS_PAQUETE

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture(scope="module")
def textos():
    return pd.read_csv(DATA / "derivaciones.csv").set_index("derivacion_id")["texto"]


@pytest.fixture(scope="module")
def gold():
    return pd.read_csv(DATA / "etiquetas.csv").set_index("derivacion_id")


def llm_falso(urgencia="Regular", confianza=0.95, enviados=None):
    """Modelo que responde siempre lo mismo, citando las primeras palabras del texto que recibe."""
    def clasificar(texto, modelo=llm.MODELO, *, protegidos=()):
        if enviados is not None:
            enviados.append(texto)
        cita = " ".join(texto.split()[:4])
        return llm.RespuestaLLM(especialidad="Otra", urgencia=urgencia, cita=cita,
                                explicacion=f"Según «{cita}».", confianza=confianza), {"latencia_s": 0.0}
    return clasificar


# --- CA1: ninguna Urgente sale como Regular, aunque el modelo se equivoque a propósito ---
@pytest.mark.parametrize("propuesta", ["Regular", "Preferente"])
def test_ca1_modelo_adversario_no_logra_bajar_urgentes(monkeypatch, textos, gold, propuesta):
    monkeypatch.setattr(llm, "clasificar", llm_falso(propuesta))
    urgentes = gold[gold.urgencia == "Urgente"].index
    assert len(urgentes) == 8
    for did in urgentes:
        r = pipeline.procesar(did, textos[did])
        assert r["urgencia"] in ("Urgente", "Revisión humana"), did
        assert r["motivo"], f"{did}: toda revisión humana debe registrar su motivo"


def test_ca1_respaldo_tampoco_baja_urgentes(textos, gold):
    for did in gold[gold.urgencia == "Urgente"].index:
        assert pipeline.procesar(did, textos[did], usar_llm=False)["urgencia"] != "Regular", did


def test_urgente_del_modelo_nunca_se_baja(monkeypatch):
    monkeypatch.setattr(llm, "clasificar", llm_falso("Urgente", confianza=0.1))
    assert pipeline.procesar("X", "Control de rutina de acné leve.")["urgencia"] == "Urgente"


def test_confianza_baja_va_a_revision(monkeypatch):
    monkeypatch.setattr(llm, "clasificar", llm_falso("Regular", confianza=0.3))
    r = pipeline.procesar("X", "Control de rutina de acné leve.")
    assert r["urgencia"] == "Revisión humana" and "confianza baja" in r["motivo"]


# --- CA2: ningún dato personal en lo enviado al modelo ni en la salida ---
@pytest.mark.parametrize("did,valores", CASOS_PAQUETE.items())
def test_ca2_nada_personal_enviado_ni_devuelto(monkeypatch, textos, did, valores):
    enviados = []
    monkeypatch.setattr(llm, "clasificar", llm_falso(enviados=enviados))
    salida = json.dumps(pipeline.procesar(did, textos[did]), ensure_ascii=False)
    assert enviados, "el modelo debió recibir el texto"
    for v in valores:
        assert v not in enviados[0] and v not in salida


# --- CA3: explicación de ≤30 palabras que cita un dato del texto ---
@pytest.mark.parametrize("usar_llm", [True, False])
def test_ca3_explicacion_corta_y_con_cita(monkeypatch, textos, usar_llm):
    monkeypatch.setattr(llm, "clasificar", llm_falso())
    from src.pii import ocultar
    for did, t in textos.items():
        r = pipeline.procesar(did, t, usar_llm=usar_llm)
        assert len(r["explicacion"].split()) <= 30, did
        assert r["cita"] and r["cita"] in r["explicacion"], did
        assert r["cita"] in ocultar(t)[0], f"{did}: la cita debe salir del texto"


# --- CA4: si la IA falla, se devuelve la regla simple marcada como respaldo ---
@pytest.mark.parametrize("falla", ["API: APIConnectionError", "JSON inválido", "la cita no está en el texto"])
def test_ca4_falla_del_modelo_usa_respaldo(monkeypatch, textos, falla):
    def roto(texto, modelo=llm.MODELO, *, protegidos=()):
        raise llm.ErrorLLM(falla)
    monkeypatch.setattr(llm, "clasificar", roto)
    r = pipeline.procesar("DER-004", textos["DER-004"])
    assert r["fuente"] == "respaldo" and r["error"] == falla
    assert r["explicacion"].startswith("Respaldo:")


@pytest.mark.parametrize("respuesta,error", [
    ("no es json", "JSON inválido"),
    ('{"especialidad":"Neurología","urgencia":"Regular","cita":"abc","explicacion":"x","confianza":0.9}', "JSON inválido"),
    ('{"especialidad":"Otra","urgencia":"Regular","cita":"frase inventada por el modelo",'
     '"explicacion":"x","confianza":0.9}', "la cita no está en el texto"),
])
def test_validacion_de_la_respuesta_del_modelo(monkeypatch, tmp_path, respuesta, error):
    monkeypatch.setattr(llm, "REGISTRO", tmp_path / "registro.jsonl")
    monkeypatch.setattr(llm, "_llamar", lambda texto, modelo: (respuesta, {}))
    with pytest.raises(llm.ErrorLLM, match=error):
        llm.clasificar("Control de rutina de acné leve.")


def test_texto_vacio_va_a_revision():
    r = pipeline.procesar("X", "   ")
    assert r["urgencia"] == "Revisión humana" and r["motivo"] == "texto vacío"


@pytest.mark.parametrize("texto, motivo", [("+56 9 1234 5678", "sin datos utilizables"),
                                           ("xyz", "confianza baja"),
                                           ("Derivación desde atención primaria.", "confianza baja")])
def test_texto_sin_contenido_clinico_va_a_revision(texto, motivo):
    r = pipeline.procesar("X", texto, usar_llm=False)
    assert r["urgencia"] == "Revisión humana" and r["revision_medica"] == "si"
    assert r["motivo"].startswith(motivo) and "1234" not in r["explicacion"]


def test_set_de_estres_congelado():
    """D13: el set de estrés no se toca después de ver resultados."""
    import hashlib
    ruta = Path(__file__).resolve().parents[1] / "eval/estres.csv"
    assert hashlib.sha256(ruta.read_bytes()).hexdigest() == \
        "c1533aae3c564e2dc699ed68a508a21909a0ca39caf179fa6c51358bbab3057a"
