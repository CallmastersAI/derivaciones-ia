"""Procesamiento de una derivación. La decisión final corresponde a una persona."""
import re

from src import llm, regla_simple
from src.alarmas import detectar, inicio_negacion, normalizar
from src.pii import RiesgoPrivacidad, ocultar, verificar_sin_fuga
from src.seguridad import REV, decidir, motivo_revision

MAX_PALABRAS = 30
_MARCADOR = re.compile(r"\[(?:RUT|NOMBRE|CORREO|TELEFONO)\]")


def _cita_literal(texto: str, cita: str) -> str:
    """Acota la cita y preserva los caracteres y espacios de la fuente."""
    patron = r"\s+".join(re.escape(p) for p in cita.split()[:15])
    m = re.search(patron, texto, re.IGNORECASE) if patron else None
    if m and not _MARCADOR.search(m.group()) and any(c.isalnum() for c in m.group()):
        return m.group()
    for fragmento in _MARCADOR.split(texto):
        inicio = re.search(r"[^\W_]", fragmento)
        if inicio:
            palabras = list(re.finditer(r"\S+", fragmento[inicio.start():]))
            fin = palabras[min(len(palabras), 10) - 1].end()
            return fragmento[inicio.start():inicio.start() + fin]
    return ""


def _explicacion(prefijo: str, base: str, cita: str, final: str, propuesta: str, motivos: list[str]) -> str:
    if final != propuesta and motivos:
        motivo = motivos[-1] if motivos[0].startswith("el detector subió") else motivos[0]
        base = f"{final}: «{cita}». Motivo: {motivo}."
    texto = prefijo + base
    if cita not in texto:
        texto = f"{prefijo}Dato: «{cita}». {base}"
    if len(texto.split()) > MAX_PALABRAS:
        texto = f"{prefijo}Se propone {final} por el siguiente dato de la derivación: «{cita}»."
    return texto


def _contradiccion(texto: str, propuesta: str) -> str:
    """Solo para el respaldo. La línea base literal se conserva para la comparación."""
    if propuesta == "Regular":
        return ""
    claves = regla_simple.URGENTE if propuesta == "Urgente" else regla_simple.PREFERENTE
    norm = normalizar(texto)
    negacion = ""
    for clave in claves:
        for m in re.finditer(re.escape(clave) + r"\w*", norm):
            inicio = inicio_negacion(norm, m.start())
            if inicio is None:
                return ""
            negacion = texto[inicio:m.end()]
    return negacion


def _revision_local(fila: dict, fuente: str, motivo: str) -> dict:
    return {**fila, "especialidad": "Otra", "urgencia": REV, "confianza": 0.0, "fuente": fuente,
            "revision_medica": "si", "explicacion": f"{motivo}. Se requiere revisión humana.",
            "motivo": motivo}


def procesar(derivacion_id: str, texto: str, usar_llm: bool = True, modelo: str = llm.MODELO) -> dict:
    limpio, hallazgos = ocultar(texto or "")
    fila = {"derivacion_id": derivacion_id, "fuente": "", "propuesta": "", "motivo": "", "error": "",
            "senales": "", "latencia_s": 0.0, "tokens_in": 0, "tokens_out": 0, "cita": "",
            "datos_ocultados": len(hallazgos)}
    if not limpio.strip():
        return _revision_local(fila, "vacío", "texto vacío")
    protegidos = [v for _, v in hallazgos]
    try:
        verificar_sin_fuga(protegidos, limpio)
        if not any(c.isalnum() for c in _MARCADOR.sub("", limpio)):
            return _revision_local(fila, "vacío", "sin datos utilizables")
        resultado = _clasificar(limpio, protegidos, usar_llm, modelo)
        verificar_sin_fuga(protegidos, *(v for v in resultado.values() if isinstance(v, str)))
        return {**fila, **resultado}
    except RiesgoPrivacidad:
        return _revision_local(fila, "privacidad", "posible dato personal sin resolver")


def _clasificar(texto: str, protegidos: list[str], usar_llm: bool, modelo: str) -> dict:
    senales = detectar(texto)
    fuentes = {"senales": " | ".join(f"{s.nivel}: {s.nombre}" for s in senales)}
    contradiccion = ""
    try:
        if not usar_llm:
            raise llm.ErrorLLM("modo sin LLM")
        resp, uso = llm.clasificar(texto, modelo, protegidos=protegidos)
        esp, propuesta, conf = resp.especialidad, resp.urgencia, resp.confianza
        cita, base = resp.cita, resp.explicacion
        if cita not in base:
            # Preferir una cita ya presente en la explicación si la fuente la respalda.
            for alternativa in re.findall("«([^»]+)»", base):
                if 2 <= len(alternativa.split()) <= 15 and alternativa in texto:
                    cita = alternativa
                    break
        fuentes.update(fuente="llm", latencia_s=uso.get("latencia_s", 0.0),
                       tokens_in=uso.get("tokens_in", 0), tokens_out=uso.get("tokens_out", 0))
    except llm.ErrorLLM as exc:
        r = regla_simple.clasificar(texto)
        esp, propuesta, conf = r["especialidad"], r["urgencia"], r["confianza"]
        cita, base = r["cita"], r["explicacion"]
        fuentes.update(fuente="respaldo", error=str(exc))
        contradiccion = _contradiccion(texto, propuesta)

    final, motivos = decidir(propuesta, conf, senales)
    if contradiccion:
        final = REV
        motivos.insert(0, "la palabra clave del respaldo está negada")
        cita = contradiccion
    elif final != propuesta and senales:
        cita = senales[0].cita
    cita = _cita_literal(texto, cita)
    respaldo = fuentes["fuente"] == "respaldo"
    prefijo = "Respaldo: " if respaldo else ""
    explicacion = _explicacion(prefijo, base, cita, final, propuesta, motivos)
    motivo = motivo_revision(final, conf, senales, motivos, respaldo)
    return {**fuentes, "especialidad": esp, "urgencia": final, "confianza": round(float(conf), 2),
            "explicacion": explicacion, "cita": cita, "propuesta": propuesta, "motivo": motivo,
            "revision_medica": "si" if motivo else "no"}
