"""EDA corto y reproducible: python -m eval.eda  ->  resultados/eda.md"""
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd

from src.pii import dv_rut, ocultar

RAIZ = Path(__file__).resolve().parents[1]
MIN_PLANTILLA = 10


def frases(texto: str) -> list[str]:
    return [f.strip() for f in re.split(r"(?<=\.)\s+", texto) if f.strip()]


def main():
    der = pd.read_csv(RAIZ / "data/derivaciones.csv")
    eti = pd.read_csv(RAIZ / "data/etiquetas.csv")
    df = der.merge(eti, on="derivacion_id", how="left")
    df["limpio"] = df.texto.map(lambda t: ocultar(t)[0])

    # Corte natural en la frecuencia: las frases administrativas aparecen en 31–120 textos y las
    # clínicas en 1–3. Plantilla = ≥10 textos; las frases con tokens de PII tampoco son clínicas.
    frec = Counter(f for t in df.limpio for f in set(frases(t)))
    plantilla = {f for f, n in frec.items() if n >= MIN_PLANTILLA}
    df["clinico"] = df.limpio.map(
        lambda t: " ".join(f for f in frases(t) if f not in plantilla and "[" not in f))

    et = df[df.urgencia.notna()]
    sin = df[df.urgencia.isna()]
    out = ["# EDA · Derivaciones (generado por `python -m eval.eda`)\n"]

    out.append(f"- {len(df)} derivaciones; {len(et)} etiquetadas; {len(sin)} sin etiqueta.")
    palabras = df.texto.str.split().str.len()
    out.append(f"- Largo en palabras: min {palabras.min()}, mediana {int(palabras.median())}, max {palabras.max()}.")
    out.append(f"- Edad: {df.edad_rango.value_counts().to_dict()}")
    out.append(f"- Frases de plantilla (en ≥{MIN_PLANTILLA} textos): {len(plantilla)}; frases distintas totales: {len(frec)}.\n")

    out.append("## Etiquetas: especialidad × urgencia\n")
    out.append(pd.crosstab(et.especialidad, et.urgencia, margins=True).to_markdown() + "\n")
    out.append("## Señal de alarma × urgencia\n")
    out.append(pd.crosstab(et.senal_de_alarma, et.urgencia).to_markdown() + "\n")

    out.append("## Contenido clínico de las 40 etiquetadas (sin plantilla)\n")
    out.append("| id | esp | urg | alarma | contenido clínico |\n|---|---|---|---|---|")
    orden = {"Urgente": 0, "Preferente": 1, "Regular": 2}
    for _, r in et.sort_values(["urgencia", "especialidad"], key=lambda s: s.map(orden) if s.name == "urgencia" else s).iterrows():
        out.append(f"| {r.derivacion_id} | {r.especialidad} | {r.urgencia} | {r.senal_de_alarma} | {r.clinico} |")

    clin_et = list(et.clinico)
    exactos = sin.clinico.isin(set(clin_et))
    out.append(f"\n## Riesgo de sobreajuste\n\n- Frases distintas en todo el paquete: {len(frec)} "
               f"({len(plantilla)} de plantilla administrativa).")
    out.append(f"- Las {len(et)} etiquetadas tienen {len(set(clin_et))} frases clínicas distintas.")
    out.append(f"- De las 80 sin etiqueta, **{exactos.sum()}** repiten textual una frase clínica etiquetada; "
               f"las otras {(~exactos).sum()} son variantes con un número o un lado cambiado:\n")
    for c in sin.clinico[~exactos].unique():
        cercana = max(clin_et, key=lambda e: SequenceMatcher(None, c, e).ratio())
        out.append(f"  - «{c}» ≈ «{cercana}»")
    out.append("\n**Consecuencia:** las 80 sin etiqueta no son una prueba independiente. Cualquier regla ajustada "
               "con las 40 acierta también en ellas por memoria. Para medir generalización hace falta un set de "
               "estrés con redacciones nuevas (sinónimos, negaciones, mayúsculas, textos vacíos o ambiguos).\n")

    neg = df.limpio.str.lower()
    out.append("## Negaciones\n")
    for patron in [r"\bsin\b", r"\bniega\b", r"\bno\b"]:
        out.append(f"- `{patron}`: {neg.str.contains(patron).sum()} textos")

    out.append("\n## Datos personales detectados\n")
    hall = [(d, t, v) for d, txt in zip(df.derivacion_id, df.texto) for t, v in ocultar(txt)[1]]
    out.append(f"- Textos con datos personales: {len({h[0] for h in hall})}; por tipo: {dict(Counter(h[1] for h in hall))}")
    ruts = [v for _, t, v in hall if t == "RUT"]
    out.append(f"- RUT con DV válido: {sum(map(dv_rut, ruts))} de {len(ruts)} (se ocultan igual).")
    out.append(f"- Etiquetadas entre ellos: {len({h[0] for h in hall} & set(et.derivacion_id))} de {len({h[0] for h in hall})}.")

    (RAIZ / "resultados").mkdir(exist_ok=True)
    (RAIZ / "resultados/eda.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
