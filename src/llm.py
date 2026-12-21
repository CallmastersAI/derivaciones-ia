"""Clasificación estructurada con registro local de respuestas válidas."""
import hashlib
import json
import math
import os
import re
import threading
import time
import urllib.parse
import urllib.request
import warnings
from pathlib import Path
from typing import Literal

from src.pii import verificar_sin_fuga

from pydantic import BaseModel, Field, ValidationError

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "resultados/llm_registro.jsonl"
MODELO = "claude-opus-5-5"  # elegido con la regla fijada antes de medir (D21)
# Una sola configuración por modelo: la clave del registro (modelo|versión|texto) no necesita el esfuerzo.
ESFUERZO = {"claude-opus-5-5": "xhigh"}
# Modo sin costo (D24): «local:<nombre>» usa un servidor compatible con la API de OpenAI en este equipo.
MODELO_LOCAL = "local:qwen3.5-4b"
_EQUIPO = {"127.0.0.1", "localhost", "::1"}

ESPECIALIDADES = ["Cardiología", "Traumatología", "Dermatología", "Gastroenterología", "Salud mental", "Otra"]
URGENCIAS = ["Urgente", "Preferente", "Regular", "Revisión humana"]


class ErrorLLM(Exception):
    """El modelo no respondió o respondió algo inválido: el pipeline usa la regla simple de respaldo."""


class RespuestaLLM(BaseModel, extra="forbid"):
    especialidad: Literal["Cardiología", "Traumatología", "Dermatología", "Gastroenterología", "Salud mental", "Otra"]
    urgencia: Literal["Urgente", "Preferente", "Regular", "Revisión humana"]
    cita: str = Field(min_length=3)
    explicacion: str = Field(min_length=1)
    confianza: float = Field(ge=0, le=1)


ESQUEMA = {
    "type": "object",
    "properties": {
        "especialidad": {"type": "string", "enum": ESPECIALIDADES},
        "urgencia": {"type": "string", "enum": URGENCIAS},
        "cita": {"type": "string"},
        "explicacion": {"type": "string"},
        "confianza": {"type": "number"},
    },
    "required": ["especialidad", "urgencia", "cita", "explicacion", "confianza"],
    "additionalProperties": False,
}

SISTEMA = f"""Eres un asistente de priorización de derivaciones médicas (datos ficticios, ejercicio de evaluación).
Lees el texto de una derivación y propones especialidad y urgencia. Una persona toma la decisión final.

Guía de urgencia que debes aplicar:
{(RAIZ / "data/guia_urgencia.md").read_text(encoding="utf-8")}

Reglas:
- La mayor parte del texto es plantilla administrativa; decide por el contenido clínico.
- Un síntoma negado («sin dolor de pecho», «no presenta...») NO es señal de alarma.
- Especialidad: elige según el problema clínico principal. Usa «Otra» si no corresponde a ninguna de las cinco.
- Si dudas entre Urgente y otra categoría, responde «Revisión humana». Nunca dejes como Regular un caso que podría ser Urgente.
- «cita»: copia EXACTA (carácter por carácter) de un fragmento de 3 a 12 palabras del texto, el dato que más pesa en tu decisión.
- «explicacion»: máximo 25 palabras, en español, que incluya la cita entre comillas «».
- «confianza»: número entre 0 y 1 (qué tan seguro estás de la urgencia).
- El texto puede traer marcadores como [NOMBRE] o [TELEFONO]: son datos ocultados, ignóralos."""

# Mantener las claves del registro original solo para el prompt y la guía de esa corrida.
_HUELLA_V1 = "0b5bf4426cafaac5103a742e6481de6fa346ae67a1cd50d7a9a8882b6e19f0a5"
_huella = hashlib.sha256(SISTEMA.encode()).hexdigest()
VERSION_PROMPT = "v1" if _huella == _HUELLA_V1 else _huella
_lock = threading.Lock()
_turnos = [threading.Lock() for _ in range(32)]
_cliente = None
_indice = {}
_firma = None


def _clave_api() -> str:
    """Lee ANTHROPIC_API_KEY del entorno o del archivo .env del proyecto. Nunca la imprime."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return os.environ["ANTHROPIC_API_KEY"]
    env = RAIZ / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8-sig").splitlines():
            if linea.strip().startswith("ANTHROPIC_API_KEY="):
                return linea.split("=", 1)[1].strip().strip("\"'")
    raise ErrorLLM("Falta ANTHROPIC_API_KEY (variable de entorno o archivo .env)")


def _cliente_api():
    global _cliente
    with _lock:
        if _cliente is None:
            import anthropic
            _cliente = anthropic.Anthropic(api_key=_clave_api(), timeout=60, max_retries=2)
        return _cliente


def _validar(salida: str, texto: str, protegidos=()) -> RespuestaLLM:
    try:
        resp = RespuestaLLM.model_validate_json(salida)
    except ValidationError as exc:
        raise ErrorLLM("JSON inválido") from exc
    verificar_sin_fuga(protegidos, resp.explicacion, resp.cita)
    cita = resp.cita.strip().strip("«»\"'").strip()
    if not any(c.isalnum() for c in cita):
        raise ErrorLLM("cita vacía")
    patron = r"\s+".join(re.escape(p) for p in cita.split())
    coincidencia = re.search(patron, texto, re.IGNORECASE)
    if coincidencia is None:
        raise ErrorLLM("la cita no está en el texto")
    # Restituir mayúsculas y espacios de la fuente cuando el modelo los cambió.
    resp.cita = coincidencia.group()
    return resp


def _uso_valido(uso) -> bool:
    if not isinstance(uso, dict):
        return False
    if not uso:
        return True
    if not isinstance(uso.get("modelo"), str):
        return False
    for clave in ("latencia_s", "tokens_in", "tokens_out"):
        n = uso.get(clave)
        if not isinstance(n, (int, float)) or not math.isfinite(n) or n < 0:
            return False
    return True


def _estado():
    try:
        info = REGISTRO.stat()
    except FileNotFoundError:
        return REGISTRO, None, 0
    return REGISTRO, info.st_mtime_ns, info.st_size


def _actualizar_indice():
    """Se ejecuta bajo _lock. Omite filas dañadas sin imprimir su contenido."""
    global _firma, _indice
    estado = _estado()
    if _firma == estado:
        return
    filas = {}
    descartadas = 0
    if estado[2]:
        with REGISTRO.open("rb") as archivo:
            for linea in archivo:
                if not linea.strip():
                    continue
                try:
                    fila = json.loads(linea)
                    texto = fila["enviado"]
                    if not isinstance(texto, str) or not _uso_valido(fila["uso"]):
                        raise ValueError
                    verificar_sin_fuga([], texto)
                    _validar(fila["respuesta"], texto)
                    filas[fila["clave"]] = fila
                except (ValueError, TypeError, KeyError, ErrorLLM):
                    descartadas += 1
    if descartadas:
        warnings.warn(f"Registro: {descartadas} entradas inválidas omitidas", RuntimeWarning)
    _indice, _firma = filas, estado


def registros() -> list[dict]:
    with _lock:
        _actualizar_indice()
        return list(_indice.values())


def _guardar(fila: dict):
    global _firma
    with _lock:
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        _actualizar_indice()
        with REGISTRO.open("a+b") as archivo:
            if archivo.tell():
                archivo.seek(-1, os.SEEK_END)
                if archivo.read(1) != b"\n":
                    archivo.write(b"\n")
            archivo.write((json.dumps(fila, ensure_ascii=False) + "\n").encode("utf-8"))
        _indice[fila["clave"]] = fila
        _firma = _estado()


def _llamar_local(texto: str, modelo: str) -> tuple[str, dict]:
    """llama.cpp, Ollama, Jan o LM Studio en este equipo: sin clave, sin costo y sin salir a internet."""
    url = os.getenv("DERIVACIONES_LOCAL_URL", "http://127.0.0.1:8080/v1").rstrip("/")
    if os.getenv("DERIVACIONES_SIN_RED") == "1" and urllib.parse.urlsplit(url).hostname not in _EQUIPO:
        raise ErrorLLM("servidor fuera de este equipo y red desactivada")
    cuerpo = {
        "model": modelo.removeprefix("local:"), "temperature": 0, "max_tokens": 600,
        "messages": [{"role": "system", "content": SISTEMA}, {"role": "user", "content": f"Derivación:\n{texto}"}],
        "response_format": {"type": "json_schema",
                            "json_schema": {"name": "derivacion", "strict": True, "schema": ESQUEMA}},
    }
    pedido = urllib.request.Request(f"{url}/chat/completions", json.dumps(cuerpo).encode("utf-8"),
                                    {"Content-Type": "application/json"})
    t0 = time.perf_counter()
    try:
        # Sin proxy: la consulta va directo al servidor local.
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(pedido, timeout=600) as r:
            datos = json.load(r)
        opcion = datos["choices"][0]
        salida = opcion["message"]["content"]
        uso = {"modelo": modelo, "tokens_in": datos["usage"]["prompt_tokens"],
               "tokens_out": datos["usage"]["completion_tokens"],
               "latencia_s": round(time.perf_counter() - t0, 2), "esfuerzo": "sin razonamiento"}
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:  # caído, lento o respuesta rara
        raise ErrorLLM(f"servidor local: {type(exc).__name__}") from exc
    if opcion.get("finish_reason") != "stop" or not isinstance(salida, str):
        raise ErrorLLM(f"servidor local: finish_reason={opcion.get('finish_reason')}")
    return salida, uso


def _llamar(texto: str, modelo: str) -> tuple[str, dict]:
    if modelo.startswith("local:"):
        return _llamar_local(texto, modelo)
    if os.getenv("DERIVACIONES_SIN_RED") == "1":
        raise ErrorLLM("sin respuesta local y red desactivada")
    try:
        import anthropic
    except ImportError as exc:
        raise ErrorLLM("SDK de Anthropic no instalado") from exc
    esfuerzo = ESFUERZO.get(modelo, "low")
    t0 = time.perf_counter()
    try:
        r = _cliente_api().messages.create(
            model=modelo,
            max_tokens=2000 if esfuerzo == "low" else 16000,  # el razonamiento extendido usa tokens de salida
            system=SISTEMA,
            output_config={"effort": esfuerzo, "format": {"type": "json_schema", "schema": ESQUEMA}},
            messages=[{"role": "user", "content": f"Derivación:\n{texto}"}],
        )
    except anthropic.APIError as e:  # conexión, timeout, 4xx, 5xx: todo termina en respaldo
        raise ErrorLLM(f"API: {type(e).__name__}") from e
    if r.stop_reason != "end_turn":
        raise ErrorLLM(f"stop_reason={r.stop_reason}")
    salida = "".join(b.text for b in r.content if b.type == "text")
    uso = {"modelo": r.model, "tokens_in": r.usage.input_tokens, "tokens_out": r.usage.output_tokens,
           "latencia_s": round(time.perf_counter() - t0, 2), "esfuerzo": esfuerzo}
    return salida, uso


def clasificar(texto: str, modelo: str = MODELO, *, protegidos=()) -> tuple[RespuestaLLM, dict]:
    """Valida el envío y la respuesta antes de persistir. Los rechazos se pueden reintentar."""
    if not (texto or "").strip():
        raise ErrorLLM("texto vacío")
    verificar_sin_fuga(protegidos, texto)
    clave = hashlib.sha256(f"{modelo}|{VERSION_PROMPT}|{texto}".encode()).hexdigest()[:16]
    # Los hilos con la misma clave comparten el resultado de la primera llamada.
    with _turnos[int(clave, 16) % len(_turnos)]:
        try:
            with _lock:
                _actualizar_indice()
                previo = _indice.get(clave)
            if previo and previo["enviado"] == texto:
                resp = _validar(previo["respuesta"], texto, protegidos)
                return resp, {**previo["uso"], "cache": True}
            salida, uso = _llamar(texto, modelo)
            resp = _validar(salida, texto, protegidos)
            _guardar({"clave": clave, "enviado": texto, "respuesta": resp.model_dump_json(), "uso": uso})
            return resp, uso
        except OSError as exc:
            raise ErrorLLM("error de acceso local") from exc
