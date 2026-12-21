"""Capa de seguridad: combina la propuesta (LLM o regla de respaldo) con el piso del detector de alarmas.

Reglas, en orden (cada una deja su motivo):
1. Piso Urgente (cuadro completo de la guía) y la propuesta es menor -> Revisión humana (desacuerdo).
2. Piso Duda (una pieza de un cuadro urgente) y la propuesta no es Urgente -> Revisión humana.
3. Piso Preferente y la propuesta es Regular -> se sube a Preferente (nadie baja lo que fijó el detector).
4. Confianza < UMBRAL y la decisión no es Urgente -> Revisión humana.
Urgente nunca se baja: si la propuesta es Urgente, queda Urgente aunque el detector no vea nada.
"""
from src.alarmas import Senal

REV = "Revisión humana"
UMBRAL_CONFIANZA = 0.6


def decidir(propuesta: str, confianza: float, senales: list[Senal]) -> tuple[str, list[str]]:
    """Devuelve (urgencia final, motivos)."""
    motivos = []
    piso = senales[0] if senales else None
    final = propuesta
    if propuesta == REV:
        motivos.append("el clasificador pidió revisión")
    elif piso and piso.nivel == "Urgente" and propuesta != "Urgente":
        final = REV
        motivos.append(f"alarma «{piso.nombre}» y el clasificador propuso {propuesta}")
    elif piso and piso.nivel == "Duda" and propuesta != "Urgente":
        final = REV
        motivos.append(f"posible alarma «{piso.nombre}» sin cuadro completo")
    elif piso and piso.nivel == "Preferente" and propuesta == "Regular":
        final = "Preferente"
        motivos.append(f"el detector subió a Preferente: «{piso.nombre}»")
    if final not in ("Urgente", REV) and confianza < UMBRAL_CONFIANZA:
        motivos.append(f"confianza baja ({confianza:.2f}) en {final}")
        final = REV
    return final, motivos


def motivo_revision(final: str, confianza: float, senales: list[Senal], motivos: list[str],
                    respaldo: bool) -> str:
    """La revisión médica puede acompañar una prioridad sin sustituirla."""
    razones = motivos.copy()
    if final == "Urgente":
        razones.append("prioridad urgente, validar de inmediato")
    if senales and not motivos:
        razones.append(f"señal detectada: {senales[0].nombre}")
    if final == "Urgente" and confianza < UMBRAL_CONFIANZA:
        razones.append("confianza baja")
    if respaldo:
        razones.append("validar propuesta de respaldo")
    return "; ".join(razones)
