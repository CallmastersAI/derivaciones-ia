"""Clasifica un CSV de derivaciones.

    python -m src.cli                                  # data/derivaciones.csv -> resultados/salida.csv
    python -m src.cli --sin-llm                        # solo regla simple + seguridad (sin red, CA4)
    python -m src.cli --entrada otro.csv --salida resultados/otra.csv --modelo claude-haiku-5-5

Escribe dos archivos: <salida>.csv con el formato exacto de formato_salida.md, y <salida>_detalle.csv con la
fuente (llm/respaldo), la propuesta original, el motivo de cada revisión humana, señales, latencia y tokens.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from src import llm
from src.pipeline import procesar
from src.pii import RiesgoPrivacidad, verificar_sin_fuga

COLUMNAS = ["derivacion_id", "especialidad", "urgencia", "explicacion", "confianza"]


DETALLE = COLUMNAS + ["fuente", "propuesta", "revision_medica", "motivo", "senales", "cita",
                      "datos_ocultados", "error", "latencia_s", "tokens_in", "tokens_out"]


def leer_entrada(ruta) -> pd.DataFrame:
    df = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if not {"derivacion_id", "texto"}.issubset(df.columns):
        raise ValueError("Se requieren derivacion_id y texto")
    ids = df.derivacion_id.str.strip()
    if ids.eq("").any() or ids.duplicated().any():
        raise ValueError("Cada derivacion_id debe ser único y tener contenido")
    for identificador in ids:
        try:
            verificar_sin_fuga([], identificador)
        except RiesgoPrivacidad as exc:
            raise ValueError("Utilice identificadores sin datos personales") from exc
    return df.assign(derivacion_id=ids)


def escribir(out: pd.DataFrame, salida: Path):
    salida.parent.mkdir(parents=True, exist_ok=True)
    detalle = salida.with_name(salida.stem + "_detalle.csv")
    with TemporaryDirectory(dir=salida.parent) as temp:
        principal = Path(temp) / salida.name
        secundario = Path(temp) / detalle.name
        out[COLUMNAS].to_csv(principal, index=False, encoding="utf-8")
        out.to_csv(secundario, index=False, encoding="utf-8")
        anterior = Path(temp) / (detalle.name + ".bak")
        if detalle.exists():
            detalle.replace(anterior)
        try:
            secundario.replace(detalle)
            principal.replace(salida)
        except OSError:
            if anterior.exists():
                anterior.replace(detalle)
            elif not secundario.exists():
                detalle.replace(secundario)
            raise


def main(argv=None):
    p = argparse.ArgumentParser(description="Clasificar y priorizar derivaciones")
    p.add_argument("--entrada", default=str(llm.RAIZ / "data/derivaciones.csv"))
    p.add_argument("--salida", type=Path)
    p.add_argument("--modelo", default=llm.MODELO)
    p.add_argument("--sin-llm", action="store_true", help="no llama al modelo: usa la regla simple de respaldo")
    p.add_argument("--hilos", type=int, default=4)
    a = p.parse_args(argv)

    if a.hilos < 1:
        p.error("--hilos debe ser positivo")
    try:
        df = leer_entrada(a.entrada)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    nombre = "salida_respaldo.csv" if a.sin_llm else "salida.csv"
    salida = a.salida or llm.RAIZ / "resultados" / nombre

    def trabajo(fila):
        return procesar(fila.derivacion_id, fila.texto, usar_llm=not a.sin_llm, modelo=a.modelo)

    with ThreadPoolExecutor(max_workers=a.hilos) as ex:
        filas = list(ex.map(trabajo, df.itertuples(index=False)))
    out = pd.DataFrame(filas, columns=DETALLE)
    escribir(out, salida)

    print(f"{len(out)} derivaciones -> {salida}")
    print(out.urgencia.value_counts().to_string())
    print(f"fuente: {out.fuente.value_counts().to_dict()}")
    if (out.fuente == "llm").any():
        llm_ = out[out.fuente == "llm"]
        print(f"tokens: entrada={llm_.tokens_in.sum()}, salida={llm_.tokens_out.sum()}, "
              f"latencia media={llm_.latencia_s.mean():.1f}s")
    errores = out[out.error != ""].error.value_counts()
    if len(errores) and not a.sin_llm:
        print("errores del LLM (usaron respaldo):\n" + errores.to_string())


if __name__ == "__main__":
    main()
