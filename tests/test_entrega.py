"""Pruebas reproducibles del contrato de entrega y cobertura de la evaluación."""
import json

import pandas as pd
import pytest

from eval import evaluar
from src import cli, llm, pipeline
from src.pii import verificar_sin_fuga
from src.seguridad import REV
from tests.test_pii import CASOS_PAQUETE
from tests.test_pipeline import llm_falso


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    monkeypatch.setenv("DERIVACIONES_SIN_RED", "1")


@pytest.mark.parametrize("defecto", ["ausente", "duplicada", "desconocida"])
def test_evaluacion_exige_cobertura_completa(defecto):
    gold = pd.read_csv(llm.RAIZ / "data/etiquetas.csv")
    pred = gold.copy()
    if defecto == "ausente":
        pred = pred[pred.derivacion_id != "DER-006"]
    elif defecto == "duplicada":
        pred = pd.concat([pred, pred[pred.derivacion_id == "DER-006"]])
    else:
        pred.loc[0, "derivacion_id"] = "OTRO"
    with pytest.raises(ValueError):
        evaluar.metricas(gold, pred)


def test_sin_registro_informa_respaldo_y_costos_ausentes(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "REGISTRO", tmp_path / "ausente.jsonl")
    casos = pd.Series(["Control anual de acné."], index=["X"])
    gold = pd.DataFrame([dict(derivacion_id="X", urgencia="Regular", especialidad="Dermatología")])
    informe = "\n".join(evaluar.evaluar("Ausente", casos, gold)[0])
    assert "Comparación incompleta" in informe and evaluar.SOLO not in informe
    assert "1 respaldo" in informe and "Sin datos de uso" in str(evaluar.costo_y_latencia())


def test_adversario_en_conjunto_propio(monkeypatch):
    monkeypatch.setattr(llm, "clasificar", llm_falso())
    casos = pd.read_csv(llm.RAIZ / "eval/estres.csv")
    urgentes = casos[casos.urgencia == "Urgente"]
    decisiones = [pipeline.procesar(r.derivacion_id, r.texto)["urgencia"] for r in urgentes.itertuples()]
    assert len(decisiones) == 15
    assert decisiones.count(REV) == 7 and decisiones.count("Regular") == 8


def test_urgente_con_baja_confianza_conserva_prioridad_y_pide_revision(monkeypatch):
    monkeypatch.setattr(llm, "clasificar", llm_falso("Urgente", 0.25))
    r = pipeline.procesar("X", "Texto ambiguo de prueba.")
    assert r["urgencia"] == "Urgente" and r["revision_medica"] == "si"
    assert "confianza baja" in r["motivo"]


@pytest.mark.parametrize("nombre,entrada,fuente,n", [
    ("salida", "data/derivaciones.csv", "llm", 120),
    ("salida_respaldo", "data/derivaciones.csv", "respaldo", 120),
    ("salida_estres", "eval/estres.csv", "llm", 41),
    ("salida_local", "data/derivaciones.csv", "llm", 120),  # D24: solo registro, sin servidor
])
def test_salida_distribuida_reproducible(tmp_path, nombre, entrada, fuente, n):
    ruta = llm.RAIZ / entrada
    datos = cli.leer_entrada(ruta).set_index("derivacion_id")
    salida = tmp_path / (nombre + ".csv")
    args = ["--entrada", str(ruta), "--salida", str(salida)]
    if fuente == "respaldo":
        args.append("--sin-llm")
    if nombre == "salida_local":
        args += ["--modelo", llm.MODELO_LOCAL]
    cli.main(args)
    publicado = llm.RAIZ / "resultados"
    detalle = tmp_path / (nombre + "_detalle.csv")
    for archivo in (salida, detalle):
        assert archivo.read_text(encoding="utf-8") == (publicado / archivo.name).read_text(encoding="utf-8")
    df = pd.read_csv(salida)
    assert list(df) == cli.COLUMNAS and len(df) == n
    assert df.derivacion_id.tolist() == datos.index.tolist()
    assert df.especialidad.isin(llm.ESPECIALIDADES).all() and df.urgencia.isin(llm.URGENCIAS).all()
    assert df.confianza.between(0, 1).all()
    detalle_df = pd.read_csv(detalle, keep_default_na=False)
    for r in detalle_df.itertuples():
        assert r.fuente == fuente
        assert r.cita and r.cita in r.explicacion and r.cita in datos.loc[r.derivacion_id, "texto"]
        assert len(r.explicacion.split()) <= 30
        assert bool(r.motivo) == (r.revision_medica == "si")
        if r.urgencia in ("Urgente", REV) or r.senales:
            assert r.revision_medica == "si"
        if fuente == "respaldo":
            assert r.explicacion.startswith("Respaldo:")
    if nombre == "salida":
        gold = pd.read_csv(llm.RAIZ / "data/etiquetas.csv")
        d = gold.merge(detalle_df, on="derivacion_id", suffixes=("", "_p"), validate="one_to_one")
        assert len(d) == 40 and d.urgencia.eq(d.urgencia_p).all()
        assert d.especialidad.eq(d.especialidad_p).sum() == 39
        faltantes = d[(d.senal_de_alarma == "si") & (d.revision_medica == "no")]
        assert faltantes.derivacion_id.tolist() == ["DER-058"]
        assert "pérdida progresiva de la audición" in d.set_index("derivacion_id").loc["DER-038", "cita"]


def test_registro_y_resultados_sin_valores_del_oraculo():
    protegidos = [v for lista in CASOS_PAQUETE.values() for v in lista]
    protegidos.extend(["Juan Pérez Soto", "12345678-9", "987654321", "JUAN.PEREZ@MAIL.COM",
                       "María José Contreras", "9 8765 4321"])
    registros = llm.registros()
    assert len(registros) == len({r["clave"] for r in registros}) >= 242
    for fila in registros:
        respuesta = json.loads(fila["respuesta"])
        verificar_sin_fuga(protegidos, fila["enviado"], respuesta["cita"], respuesta["explicacion"])
    for archivo in (llm.RAIZ / "resultados").iterdir():
        if archivo.suffix in {".csv", ".md", ".jsonl"}:
            texto = archivo.read_text(encoding="utf-8").casefold()
            assert all(v.casefold() not in texto for v in protegidos)
