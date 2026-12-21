"""Arma los datos de la demo estática desde resultados/ y copia el código que corre en el navegador.

Uso: python -m demo.construir   (desde la raíz del proyecto; no llama a ningún modelo)
"""
import csv
import json
import shutil
from pathlib import Path

from src.pii import ocultar

RAIZ = Path(__file__).resolve().parent.parent
DEMO = RAIZ / "demo"
# Casos propios cuyo texto original (con datos ficticios) se ofrece en «Pruébalo».
EJEMPLOS = ["EST-40", "EST-02", "EST-14", "EST-38", "EST-23"]
# Código puro de Python que Pyodide ejecuta tal cual; llm.py se reemplaza en el navegador por un módulo sin red.
MODULOS = ["pii.py", "alarmas.py", "regla_simple.py", "seguridad.py", "pipeline.py"]


def _csv(ruta: Path) -> list[dict]:
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _tabla(md: str, titulo: str) -> dict:
    """Primera tabla markdown bajo el encabezado dado."""
    lineas = md[md.index(titulo):].splitlines()
    filas = [l for l in lineas[next(i for i, l in enumerate(lineas) if l.startswith("|")):]]
    filas = filas[:next((i for i, l in enumerate(filas) if not l.startswith("|")), len(filas))]
    celdas = [[c.strip() for c in l.strip("|").split("|")] for l in filas if not l.startswith("|:")]
    return {"columnas": celdas[0][1:], "filas": [{"medida": c[0], "valores": c[1:]} for c in celdas[1:]]}


def _caso(fila: dict, texto: str, etiqueta: dict | None) -> dict:
    limpio, _ = ocultar(texto)
    return {
        "id": fila["derivacion_id"], "texto": limpio, "especialidad": fila["especialidad"],
        "urgencia": fila["urgencia"], "propuesta": fila["propuesta"], "confianza": float(fila["confianza"]),
        "explicacion": fila["explicacion"], "cita": fila["cita"], "motivo": fila["motivo"],
        "revision": fila["revision_medica"] == "si", "senales": fila["senales"], "fuente": fila["fuente"],
        "ocultados": int(fila["datos_ocultados"]), "etiqueta": etiqueta,
    }


def datos() -> dict:
    entrada = {f["derivacion_id"]: f for f in _csv(RAIZ / "data" / "derivaciones.csv")}
    etiquetas = {f["derivacion_id"]: {"especialidad": f["especialidad"], "urgencia": f["urgencia"]}
                 for f in _csv(RAIZ / "data" / "etiquetas.csv")}
    estres = {f["derivacion_id"]: f for f in _csv(RAIZ / "eval" / "estres.csv")}
    md = (RAIZ / "resultados" / "metricas.md").read_text(encoding="utf-8")

    paquete = [_caso(f, entrada[f["derivacion_id"]]["texto"], etiquetas.get(f["derivacion_id"]))
               for f in _csv(RAIZ / "resultados" / "salida_detalle.csv")]
    propios = []
    for f in _csv(RAIZ / "resultados" / "salida_estres_detalle.csv"):
        e = estres[f["derivacion_id"]]
        caso = _caso(f, e["texto"], {"especialidad": e["especialidad"], "urgencia": e["urgencia"]})
        propios.append({**caso, "tipo": e["tipo"]})

    return {
        "paquete": paquete, "estres": propios,
        "ejemplos": [{"id": i, "tipo": estres[i]["tipo"], "texto": estres[i]["texto"]} for i in EJEMPLOS],
        "tablas": {"paquete": _tabla(md, "# Paquete"), "estres": _tabla(md, "# Estrés"),
                   "costo": _tabla(md, "# Costo estimado")},
    }


def construir() -> dict:
    d = datos()
    (DEMO / "datos.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    destino = DEMO / "py" / "src"
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in MODULOS:
        shutil.copyfile(RAIZ / "src" / nombre, destino / nombre)
    return d


if __name__ == "__main__":
    d = construir()
    print(f"{len(d['paquete'])} derivaciones, {len(d['estres'])} casos propios, {len(MODULOS)} módulos copiados")
