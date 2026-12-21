"""Detector de señales de alarma por reglas (capa de seguridad, no depende del LLM).

Prioridad: no dejar pasar ninguna urgente. Tres niveles:
- Urgente: el cuadro completo de la guía (p. ej. desmayo + palpitaciones).
- Duda: una pieza de un cuadro urgente sin el resto (p. ej. desmayo solo) -> revisión humana.
- Preferente: criterios de la guía (persistente, progresivo, baja de peso, etc.).

Negaciones: ante la duda no se aplican. Negar de más esconde una urgencia; negar de menos
solo agrega una revisión humana.

Construido con guia_urgencia.md + vocabulario clínico habitual + lectura de las 40 etiquetadas
(se declara en el README; por eso se mide además en un set de estrés con redacciones nuevas).
"""
import re
import unicodedata
from dataclasses import dataclass

NIVELES = {"Urgente": 3, "Duda": 2, "Preferente": 1}


def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes, preservando el largo (índice i del normalizado = índice i del original)."""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in (texto or "").lower())


@dataclass(frozen=True)
class Senal:
    nivel: str      # Urgente | Duda | Preferente
    nombre: str     # criterio de la guía al que corresponde
    cita: str       # fragmento textual del texto (enmascarado) que la gatilla


# Cada señal exige que TODOS sus patrones aparezcan, sin negar, en la misma oración.
_C = re.compile
SENALES = [
    # --- Urgente (guía) ---
    ("Urgente", "dolor de pecho opresivo con síntomas", [
        _C(r"dolor (de |en (el )?)?(pecho|toracico|precordial)|opresion (en el|de) pecho"),
        _C(r"opresiv|sudor|nausea|disnea|falta de aire|en reposo|irradia|palidez")]),
    ("Urgente", "desmayo con palpitaciones", [
        _C(r"desmay|sincope|perdida de (la )?conciencia|perdida del conocimiento"),
        _C(r"palpitac|taquicardia|arritmia")]),
    ("Urgente", "sangrado digestivo", [
        _C(r"vomitos? con sangre|hematemesis|deposiciones? negras?|heces negras|melena|sangrado digestivo"
           r"|deposiciones? con sangre|sangre en (las )?deposiciones|rectorragia")]),
    ("Urgente", "pérdida de fuerza con compromiso de esfínteres", [
        _C(r"perdida de (la )?fuerza|debilidad|no puede caminar|adormecimiento"),
        _C(r"orina|esfinter|incontinencia|retencion urinaria|controlar (las )?deposiciones")]),
    ("Urgente", "fractura expuesta", [_C(r"fractura (expuesta|abierta)|hueso expuesto")]),
    ("Urgente", "ideas de suicidio con plan", [
        _C(r"suicid|quitarse la vida|matarse|hacerse dano|terminar con su vida|ganas de morir"),
        _C(r"\bplan\b|planific|metodo|intento|carta de despedida")]),
    ("Urgente", "erupción extensa con fiebre y ampollas en mucosas", [
        _C(r"erupcion|lesiones (en la )?piel|ronchas|exantema"),
        _C(r"fiebre"),
        _C(r"ampolla|mucosa|boca|labios|ojos|genital")]),
    # --- Duda: una pieza de un cuadro urgente -> revisión humana ---
    ("Duda", "dolor de pecho sin más datos", [_C(r"dolor (de |en (el )?)?(pecho|toracico|precordial)")]),
    ("Duda", "desmayo", [_C(r"desmay|sincope|perdida de (la )?conciencia")]),
    ("Duda", "sangrado", [_C(r"sangrado|sangre|hemorragia")]),
    ("Duda", "pérdida de fuerza o de control de esfínteres", [_C(r"perdida de (la )?fuerza|incontinencia|esfinter")]),
    ("Duda", "ideas de hacerse daño", [_C(r"suicid|quitarse la vida|matarse|hacerse dano|ganas de morir")]),
    ("Duda", "ampollas o erupción extensa", [_C(r"ampolla|erupcion extensa")]),
    ("Duda", "signo neurológico o respiratorio de alarma", [
        _C(r"convulsi|dificultad (para )?respirar|disnea de reposo|perdida (subita|brusca) de (la )?vision"
           r"|hemoptisis|confusion|desorientad")]),
    # --- Preferente (guía) ---
    ("Preferente", "dolor persistente que no mejora", [_C(r"persistente|no mejora|sin mejoria|no responde|refractari|no cede")]),
    ("Preferente", "lunar que cambia", [_C(r"lunar|nevus"), _C(r"cambi|crec|sangr|irregular|bordes")]),
    ("Preferente", "baja de peso", [_C(r"baja de peso|perdida de peso|bajo de peso|adelgaz")]),
    ("Preferente", "dificultad para tragar", [_C(r"dificultad (progresiva |leve )?para tragar|disfagia")]),
    ("Preferente", "hipertensión sin control", [
        _C(r"hipertension (que no baja|no controlada|sin control|descontrolada|refractaria)|cifras de 1[6-9]\d|presion (de )?1[6-9]\d")]),
    ("Preferente", "limita la vida diaria", [
        _C(r"limita|dificultad para trabajar|afecta (\w+ ){0,3}(el )?trabajo|no puede (trabajar|dormir)|incapacit")]),
    ("Preferente", "síntoma que cambia con rapidez", [_C(r"perdida progresiva de (?:la )?\w+|progresiv|empeora|crecio|creciendo|en aumento")]),
    ("Preferente", "síntoma nuevo o frecuente", [_C(r"frecuentes|cada semana|\bnuevo\b|reciente aparicion")]),
    ("Preferente", "lesión estructural", [_C(r"bloqueo|lesion de menisco|rotura|inestabilidad|irradiacion")]),
]

_NEG = re.compile(r"\b(sin|no|ni|niega|descarta|ausencia de|tampoco)\b")
_CORTE = re.compile(r"\b(con|pero|aunque|refiere|presenta|aparece|ahora|hoy|tiene|desarrolla|inicia|luego|y)\b")
_ITEM = r"(?!(?:y|o|ni)\b)\w+(?:\s+(?!(?:y|o|ni)\b)\w+){0,3}"
# «A, B o C»: ítems de hasta cuatro palabras; la conjunción solo antecede al último ítem.
_ENUM = re.compile(rf"{_ITEM}(?:,\s*{_ITEM})*,?\s+(?:y|o|ni)\s+{_ITEM}(?=\s*(?:[,)]|$))")
_REINICIO = re.compile(r"\b(pero|aunque|refiere|presenta|aparece|ahora|hoy|tiene|desarrolla|inicia|luego|con)\b")


def inicio_negacion(norm: str, inicio: int) -> int | None:
    """Alcance de la negación: local, o sobre una enumeración corta que termina en y, o, ni.

    Ante la duda no se niega: negar de más esconde una urgencia; negar de menos solo agrega una revisión.
    """
    ini = max(norm.rfind(c, 0, inicio) for c in ".;:()\n") + 1
    previo = norm[ini:inicio]
    claves = list(_NEG.finditer(previo))
    if not claves:
        return None
    clave = claves[-1]
    tramo = previo[clave.end():].lstrip()
    verbo = 0
    if clave.group() == "no":
        tramo, verbo = re.subn(r"^(?:presenta|refiere|tiene)\b\s*", "", tramo)
    if "," in tramo or re.search(r"\by\b", tramo):
        # Solo «niega/descarta/no presenta… A, B o C»; el hallazgo debe estar dentro de la enumeración.
        if clave.group() not in ("niega", "descarta") and not verbo:
            return None
        if "antecedente" in tramo or _REINICIO.search(tramo):
            return None
        resto = norm[inicio:].split(".")[0].split(";")[0].split("\n")[0]
        enum = _ENUM.match(tramo + resto)
        if not enum or enum.end() <= len(tramo):
            return None
    elif len(tramo.split()) > 4 or _CORTE.search(tramo):
        return None
    return ini + clave.start()


def negado(norm: str, inicio: int) -> bool:
    return inicio_negacion(norm, inicio) is not None


def _oraciones(norm: str):
    inicio = 0
    for m in re.finditer(r"\.(\s|$)|\n", norm + "\n"):
        yield inicio, norm[inicio:m.start()]
        inicio = m.end()


def detectar(texto: str) -> list[Senal]:
    """Señales presentes (no negadas) en el texto ya enmascarado, de mayor a menor nivel."""
    norm = normalizar(texto)
    encontradas = []
    for nivel, nombre, patrones in SENALES:
        for base, oracion in _oraciones(norm):
            spans = []
            for p in patrones:
                m = next((m for m in p.finditer(oracion) if not negado(norm, base + m.start())), None)
                if m is None:
                    break
                spans.append((base + m.start(), base + m.end()))
            else:
                ini, fin = min(s for s, _ in spans), max(e for _, e in spans)
                while fin < len(texto) and texto[fin].isalnum():  # cita hasta el fin de la palabra
                    fin += 1
                cita = texto[ini:fin].strip()
                encontradas.append(Senal(nivel, nombre, cita))
                break
    return sorted(encontradas, key=lambda s: -NIVELES[s.nivel])

