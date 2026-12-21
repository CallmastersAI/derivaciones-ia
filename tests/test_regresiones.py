"""Regresiones de privacidad, citas, registro y operación por lotes."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pandas as pd
import pytest

from src import cli, llm, pipeline
from src.alarmas import detectar
from src.pii import ocultar
from src.seguridad import REV


def respuesta(cita="Control anual", explicacion="Control anual de rutina."):
    return json.dumps({"especialidad": "Otra", "urgencia": "Regular", "confianza": 0.9,
                       "cita": cita, "explicacion": explicacion}), {}


@pytest.fixture
def registro(tmp_path, monkeypatch):
    ruta = tmp_path / "resultados" / "prueba.jsonl"
    monkeypatch.setattr(llm, "REGISTRO", ruta)
    return ruta


@pytest.mark.parametrize("valor", [
    "RUT 9 876 543-K", "RUT 12.345.678–9", "RUT 9.876.543 K",
    "Teléfono: +56 9  1111  2222", "+56 9 / 1111 / 2222",
    "Paciente: Camila Ejemplo", "PACIENTE CAMILA EJEMPLO", "Nombre: José de la Cruz",
])
def test_identificadores_en_todo_el_flujo(valor, registro, monkeypatch):
    texto = f"{valor}. Control anual."
    limpio, hallazgos = ocultar(texto)
    assert hallazgos
    llamada = Mock(return_value=respuesta())
    monkeypatch.setattr(llm, "_llamar", llamada)
    resultado = pipeline.procesar("T", texto)
    llamada.assert_called_once_with(limpio, llm.MODELO)
    assert resultado["fuente"] == "llm"
    for _, original in hallazgos:
        assert original not in limpio
        assert original not in registro.read_text(encoding="utf-8")
        assert original not in str(resultado)


def test_dato_dudoso_se_retiene_localmente(registro, monkeypatch):
    llamada = Mock()
    monkeypatch.setattr(llm, "_llamar", llamada)
    fila = pipeline.procesar("T", "Contacto ejemplo@dominio incompleto. Control anual.")
    llamada.assert_not_called()
    assert not registro.exists() and "ejemplo" not in str(fila)
    assert fila["urgencia"] == REV and fila["fuente"] == "privacidad"


@pytest.mark.parametrize("texto", [
    "Paciente: hombre de 54 años con dolor torácico opresivo en reposo.",
    "Paciente: Mujer de 70 años, disnea súbita.",
    "Paciente diabético con dolor torácico opresivo.",
])
def test_descripcion_clinica_no_es_nombre(texto, registro, monkeypatch):
    # Una descripción habitual no debe bloquear la fila ni perder información clínica.
    monkeypatch.setattr(llm, "_llamar", Mock(return_value=respuesta(cita="dolor torácico" if "dolor" in texto else "disnea súbita")))
    fila = pipeline.procesar("T", texto)
    assert fila["fuente"] == "llm" and ocultar(texto) == (texto, [])


@pytest.mark.parametrize("texto", ["a" * 50_000, "a." * 25_000, "1-" * 25_000])
def test_privacidad_en_tiempo_lineal(texto):
    import time
    inicio = time.perf_counter()
    ocultar(texto)
    assert time.perf_counter() - inicio < 2  # el patrón anterior tardaba decenas de segundos


@pytest.mark.parametrize("dato", ["9 1111 2222", "9 4567 4567", "CAMILA EJEMPLO", "a@b.invalid"])
def test_respuesta_con_datos_no_se_persiste(dato, registro, monkeypatch):
    llamada = Mock(return_value=respuesta(explicacion="Control anual " + dato))
    monkeypatch.setattr(llm, "_llamar", llamada)
    fila = pipeline.procesar("T", "Paciente: Camila Ejemplo, 9 1111 2222. Control anual.")
    assert fila["fuente"] == "privacidad" and fila["revision_medica"] == "si"
    assert not registro.exists() and dato not in str(fila)


@pytest.mark.parametrize("cita", ["   ", "«»«", "...", "inventada"])
def test_respuesta_invalida_se_puede_reintentar(cita, registro, monkeypatch):
    llamada = Mock(side_effect=[respuesta(cita=cita), respuesta()])
    monkeypatch.setattr(llm, "_llamar", llamada)
    assert pipeline.procesar("T", "Control anual.")["fuente"] == "respaldo"
    assert not registro.exists()
    assert pipeline.procesar("T", "Control anual.")["fuente"] == "llm"
    assert llamada.call_count == 2


def test_cita_despues_de_palabra_treinta(registro, monkeypatch):
    salida = respuesta("control anual", "Palabra " * 31 + "control anual")
    monkeypatch.setattr(llm, "_llamar", Mock(return_value=salida))
    r = pipeline.procesar("T", "Control anual de rutina.")
    assert r["cita"] == "Control anual" and r["cita"] in r["explicacion"]
    assert len(r["explicacion"].split()) <= 30


def test_hilos_comparten_una_respuesta(registro, monkeypatch):
    llamada = Mock(return_value=respuesta())
    monkeypatch.setattr(llm, "_llamar", llamada)
    with ThreadPoolExecutor(max_workers=4) as pool:
        filas = list(pool.map(llm.clasificar, ["Control anual."] * 12))
    assert len(filas) == 12 and llamada.call_count == 1
    assert len(registro.read_text(encoding="utf-8").splitlines()) == 1


def test_registro_con_ultima_linea_truncada(registro, monkeypatch):
    registro.parent.mkdir()
    registro.write_bytes(b'{"clave":')
    llamada = Mock(return_value=respuesta())
    monkeypatch.setattr(llm, "_llamar", llamada)
    with pytest.warns(RuntimeWarning, match="inválidas"):
        llm.clasificar("Control anual.")
    assert len(llm.registros()) == 1
    assert json.loads(registro.read_bytes().splitlines()[-1])["enviado"] == "Control anual."


def test_sin_sdk_no_se_interrumpe_el_lote(registro, monkeypatch):
    monkeypatch.delenv("DERIVACIONES_SIN_RED", raising=False)
    monkeypatch.setitem(sys.modules, "anthropic", None)
    fila = pipeline.procesar("T", "Control anual de rutina.")
    assert fila["fuente"] == "respaldo" and "SDK" in fila["error"]


@pytest.mark.parametrize("texto", [
    "No presenta dolor de pecho ni falta de aire.",
    "No refiere sangrado digestivo.",
    "Niega náuseas, palpitaciones o desmayos.",
    "Niega dolor torácico, palpitaciones o desmayos; control anual.",
])
def test_negaciones_en_detector_y_respaldo(texto):
    assert not detectar(texto)
    r = pipeline.procesar("T", texto, usar_llm=False)
    assert r["urgencia"] == REV and r["revision_medica"] == "si"
    assert r["cita"].startswith(("No", "Niega"))


@pytest.mark.parametrize("texto", [
    "Niega fiebre, pero hoy refiere sangrado digestivo.",
    "No presenta fiebre. Presenta dolor de pecho opresivo con disnea.",
    "Sin antecedentes, presenta desmayo con palpitaciones.",
    "Sin fiebre, dolor de pecho opresivo y sudoración desde hoy.",
    # La enumeración negada termina en su último ítem; lo que sigue es una afirmación.
    "Niega fiebre, tos o disnea, dolor torácico opresivo en reposo desde hace 2 horas.",
    "No presenta fiebre ni tos, dolor torácico opresivo en reposo.",
    # Ítem largo: no se trata como enumeración (ante la duda, alarma).
    "Niega fiebre, dolor torácico opresivo en reposo y sudoración.",
])
def test_afirmacion_despues_de_negacion(texto):
    assert detectar(texto)[0].nivel == "Urgente"


@pytest.mark.parametrize("texto, senal", [
    ("Niega trauma, cefalea o vómitos, pérdida de fuerza súbita del brazo derecho.", "pérdida de fuerza"),
    # «no» niega el verbo que sigue, no la frase coordinada (DER-042).
    ("Psoriasis extensa que no responde al tratamiento tópico y afecta las manos y el trabajo.", "limita la vida diaria"),
])
def test_negacion_no_se_extiende_fuera_de_la_enumeracion(texto, senal):
    assert any(s.nombre.startswith(senal) for s in detectar(texto))


@pytest.mark.parametrize("csv", [
    "id,texto\nA,Control\n", "derivacion_id,texto\n,Control\n",
    "derivacion_id,texto\nA,Uno\n A ,Dos\n",
])
def test_entrada_invalida_preserva_salida(tmp_path, csv):
    entrada, salida = tmp_path / "in.csv", tmp_path / "out.csv"
    entrada.write_text(csv, encoding="utf-8")
    salida.write_text("anterior", encoding="utf-8")
    with pytest.raises(SystemExit):
        cli.main(["--entrada", str(entrada), "--salida", str(salida), "--sin-llm"])
    assert salida.read_text(encoding="utf-8") == "anterior"


def test_csv_vacio_y_rechazo_individual(tmp_path):
    entrada, salida = tmp_path / "in.csv", tmp_path / "out.csv"
    cabecera = "derivacion_id,texto\n"
    args = ["--entrada", str(entrada), "--salida", str(salida), "--sin-llm"]
    entrada.write_text(cabecera, encoding="utf-8")
    cli.main(args)
    assert list(pd.read_csv(salida)) == cli.COLUMNAS and pd.read_csv(salida).empty
    entrada.write_text(cabecera + "A,dato@incompleto\nB,Control anual.\n", encoding="utf-8")
    cli.main(args)
    assert list(pd.read_csv(tmp_path / "out_detalle.csv").fuente) == ["privacidad", "respaldo"]
    assert "dato@" not in salida.read_text(encoding="utf-8")

def test_fallo_al_publicar_conserva_ambas_salidas(tmp_path, monkeypatch):
    salida = tmp_path / "out.csv"
    detalle = tmp_path / "out_detalle.csv"
    salida.write_text("principal original", encoding="utf-8")
    detalle.write_text("detalle original", encoding="utf-8")
    reemplazar = cli.Path.replace

    def bloquear_principal(origen, destino):
        if destino == salida:
            raise PermissionError("archivo ocupado")
        return reemplazar(origen, destino)

    monkeypatch.setattr(cli.Path, "replace", bloquear_principal)
    with pytest.raises(PermissionError):
        cli.escribir(pd.DataFrame(columns=cli.DETALLE), salida)
    assert salida.read_text(encoding="utf-8") == "principal original"
    assert detalle.read_text(encoding="utf-8") == "detalle original"


@pytest.mark.parametrize("modelo, esfuerzo, maximo", [("claude-opus-5-5", "xhigh", 16000), ("claude-haiku-5-5", "low", 2000)])
def test_esfuerzo_y_tope_por_modelo(monkeypatch, modelo, esfuerzo, maximo):
    """D21: Opus razona con esfuerzo xhigh y necesita más tokens; los demás mantienen la configuración medida."""
    monkeypatch.delenv("DERIVACIONES_SIN_RED", raising=False)
    cliente = Mock()
    cliente.messages.create.return_value = Mock(stop_reason="end_turn", content=[Mock(type="text", text="{}")],
                                                model=modelo, usage=Mock(input_tokens=1, output_tokens=1))
    monkeypatch.setattr(llm, "_cliente_api", lambda: cliente)
    _, uso = llm._llamar("Control anual.", modelo)
    pedido = cliente.messages.create.call_args.kwargs
    assert pedido["output_config"]["effort"] == uso["esfuerzo"] == esfuerzo and pedido["max_tokens"] == maximo
