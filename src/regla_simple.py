"""Regla simple de palabras clave: línea base (R5) y respaldo cuando el LLM no responde (R6/CA4).

Deliberadamente ingenua, como la escribiría alguien leyendo la guía en cinco minutos:
palabras literales, sin negaciones ni contexto. Así la comparación muestra qué aporta el componente.
"""
import re

from src.alarmas import normalizar

URGENTE = ["dolor de pecho", "desmayo", "sangrado", "perdida de fuerza", "esfinter",
           "fractura expuesta", "suicid", "ampollas"]
PREFERENTE = ["persistente", "no mejora", "lunar", "baja de peso", "tragar", "hipertension"]

ESPECIALIDADES = {
    "Cardiología": ["pecho", "toracic", "corazon", "cardi", "palpitacion", "hipertension", "presion arterial",
                    "soplo", "infarto", "desmayo", "colesterol", "electrocardiograma"],
    "Traumatología": ["fractura", "rodilla", "hombro", "lumbar", "columna", "tobillo", "esguince", "codo",
                      "talon", "cadera", "menisco", "hueso", "tibia", "kinesiologia"],
    "Dermatología": ["piel", "lunar", "acne", "psoriasis", "verruga", "dermatitis", "erupcion", "ampolla", "mancha"],
    "Gastroenterología": ["abdominal", "estomago", "vomito", "deposicion", "reflujo", "colon", "tragar",
                          "colonoscopia", "diarrea", "higado"],
    "Salud mental": ["animo", "depresion", "angustia", "ansiedad", "estres", "suicid", "quitarse la vida",
                     "hacerse dano", "panico"],
}


def _buscar(palabras: list[str], norm: str, texto: str) -> list[str]:
    """Palabras clave presentes, devueltas tal como aparecen en el texto original (para citar)."""
    citas = []
    for p in palabras:
        m = re.search(re.escape(p) + r"\w*", norm)
        if m:
            citas.append(texto[m.start():m.end()])
    return citas


def clasificar(texto: str) -> dict:
    norm = normalizar(texto)
    urg_kw, pref_kw = _buscar(URGENTE, norm, texto), _buscar(PREFERENTE, norm, texto)
    urgencia, kw_u = ("Urgente", urg_kw) if urg_kw else ("Preferente", pref_kw) if pref_kw else ("Regular", [])

    puntajes = {esp: _buscar(kws, norm, texto) for esp, kws in ESPECIALIDADES.items()}
    esp, kw_e = max(puntajes.items(), key=lambda kv: len(kv[1]))  # empate: el primero del diccionario
    if not kw_e:
        esp = "Otra"

    partes = []
    if kw_u:
        partes.append(f"«{kw_u[0]}» → {urgencia}")
    if kw_e:
        partes.append(f"«{kw_e[0]}» → {esp}")
    if partes:
        explicacion = "Palabras clave: " + "; ".join(partes) + "."
        cita = (kw_u or kw_e)[0]
    else:
        # Sin palabras clave: se cita la primera oración tras el encabezado para cumplir CA3.
        oraciones = [o for o in re.split(r"(?<=\.)\s+", (texto or "").strip()) if o]
        cita = " ".join((oraciones[1] if len(oraciones) > 1 else (oraciones or [""])[0]).split()[:10])
        explicacion = f"Sin palabras clave; se asume {urgencia} y {esp}. Texto: «{cita}»." if cita else \
            "Texto vacío: sin datos para clasificar."
    confianza = round(0.2 + 0.2 * bool(kw_u) + 0.2 * bool(kw_e), 2)
    return {"especialidad": esp, "urgencia": urgencia, "explicacion": explicacion,
            "confianza": confianza, "cita": cita}
