"""Ocultamiento local y segunda barrera de privacidad para datos ficticios."""
import re
import unicodedata


class RiesgoPrivacidad(ValueError):
    """Se rechaza la fila sin incluir en el error el dato que activó la barrera."""


# Los RUT de la prueba tienen DV inválido. Se ocultan por forma, incluso sin puntos.
_GUION = r"[-‐‑‒–—−]"
_CUERPO = r"\d{1,2}[. \t]*\d{3}[. \t]*\d{3}"
_SEP = r"[\s./()‐‑–—-]*"
_PATRONES = [
    # El lookbehind evita reintentar desde cada carácter de una palabra larga (tiempo cuadrático).
    ("CORREO", re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("RUT", re.compile(rf"(?<![\w.]){_CUERPO}\s*{_GUION}\s*[\dkK](?!\w)")),
    ("RUT", re.compile(rf"(?i)\brut\s*:?\s*{_CUERPO}\s*[\dk]\b")),
    ("TELEFONO", re.compile(rf"(?<![\w+])(?:\+?56{_SEP})?\(?\d(?:{_SEP}\d){{7,9}}(?!\w)")),
]
_GATILLO = r"(?i:\b(?:paciente|nombre|sr\.|sra\.|srta\.|don|doña|llamad[oa]|hij[oa] de|madre|padre))"
_PARTE = r"[A-ZÁÉÍÓÚÑÜ][a-zA-ZáéíóúñüÁÉÍÓÚÑÜ'’-]+"
# Descripciones clínicas habituales tras «Paciente:» que no son nombres («Paciente: hombre de 54 años»).
_DESCRIPCION = (r"(?!(?i:hombre|mujer|var[oó]n|masculin[oa]|femenin[oa]|adult[oa]|niñ[oa]|lactante|adolescente"
                r"|joven|mayor|menor|ancian[oa]|embarazada|diab[eé]tic[oa]|hipertens[oa]|portador[a]?|conocid[oa]"
                r"|sexo|edad|con|sin|en|que|un|una|refiere|presenta|consulta|cursa)\b)")
_NOMBRE = re.compile(rf"({_GATILLO}(?:\s*:\s*|\s+)){_DESCRIPCION}({_PARTE}(?:\s+(?:(?:de|del|la)\s+)*{_PARTE}){{0,4}})")

# Barrera independiente. Una secuencia dudosa se queda en el equipo aunque los
# patrones específicos no hayan podido identificar el formato.
_SOSPECHOSO = re.compile(
    r"@|(?<!\d)\d(?:[\W_]*\d){7}|"
    r"(?i:\b(?:rut|fono|tel[eé]fono|celular)\b\s*:?\s*[+(]?\d)|"
    rf"(?i:\b(?:nombre|paciente)\s*:\s*){_DESCRIPCION}(?i:[a-záéíóúñ])|"
    rf"(?i:\b(?:paciente|nombre|sr\.|sra\.))\s+{_DESCRIPCION}[A-ZÁÉÍÓÚÑ][\w'-]+"
)


def ocultar(texto: str) -> tuple[str, list[tuple[str, str]]]:
    if not isinstance(texto, str):
        return "", []
    hallazgos = []

    def sustituir(tipo):
        def reemplazar(m):
            hallazgos.append((tipo, m.group(0)))
            return f"[{tipo}]"
        return reemplazar

    for tipo, patron in _PATRONES:
        texto = patron.sub(sustituir(tipo), texto)

    def nombre(m):
        hallazgos.append(("NOMBRE", m.group(2)))
        return m.group(1) + "[NOMBRE]"

    texto = _NOMBRE.sub(nombre, texto)
    return texto, hallazgos


def _nucleo(valor: str) -> str:
    normal = unicodedata.normalize("NFKD", valor.casefold())
    return "".join(c for c in normal if c.isalnum())


def verificar_sin_fuga(valores, *textos: str) -> None:
    """Bloquea formatos sospechosos y reapariciones con otros separadores."""
    protegidos = [_nucleo(v) for v in valores]
    for texto in textos:
        if _SOSPECHOSO.search(texto) or ocultar(texto)[1]:
            raise RiesgoPrivacidad("Posible identificador personal")
        if protegidos:
            normal = _nucleo(texto)
            if any(v and (v in normal if len(v) >= 5 else v in texto.casefold().split()) for v in protegidos):
                raise RiesgoPrivacidad("Reaparición de identificador personal")


def dv_rut(rut: str) -> bool:
    """True si el dígito verificador es válido (solo para reportar; NO decide si se oculta)."""
    limpio = re.sub(r"[^\dkK]", "", rut).upper()
    if not re.fullmatch(r"\d{7,8}[\dK]", limpio):
        return False
    cuerpo, dv = limpio[:-1], limpio[-1]
    s = sum(int(d) * f for d, f in zip(reversed(cuerpo), [2, 3, 4, 5, 6, 7] * 3))
    esperado = {11: "0", 10: "K"}.get(11 - s % 11, str(11 - s % 11))
    return dv == esperado
