"""Evaluación reproducible contra las 40 etiquetadas: python -m eval.evaluar  ->  resultados/metricas.md

Métrica principal (R3, asimetría del daño): Urgentes atendidas de forma segura
(predichas Urgente o Revisión humana) / Urgentes reales, con requisito duro de 0 Urgente→Regular (CA1).
"""
import os
from pathlib import Path

import pandas as pd

from src import llm, regla_simple
from src.alarmas import detectar
from src.cli import leer_entrada
from src.seguridad import decidir
from src.pii import ocultar
from src.pipeline import procesar

RAIZ = Path(__file__).resolve().parents[1]
REV = "Revisión humana"

# Costo de cada error (real, predicho). Revisión humana cuesta 1 (tiempo de una persona), no 0.
COSTO = {("Urgente", "Regular"): 10, ("Urgente", "Preferente"): 5, ("Preferente", "Regular"): 3,
         ("Regular", "Urgente"): 2, ("Regular", "Preferente"): 1, ("Preferente", "Urgente"): 1}


def costo(real: str, pred: str) -> int:
    if real == pred:
        return 0
    return 1 if pred == REV else COSTO[(real, pred)]


def f1_macro(reales, predichos) -> float:
    clases = sorted(set(reales) | set(predichos))
    f1 = []
    for c in clases:
        tp = sum(r == c and p == c for r, p in zip(reales, predichos))
        fp = sum(r != c and p == c for r, p in zip(reales, predichos))
        fn = sum(r == c and p != c for r, p in zip(reales, predichos))
        f1.append(2 * tp / (2 * tp + fp + fn))
    return sum(f1) / len(f1)


def metricas(gold: pd.DataFrame, pred: pd.DataFrame) -> dict:
    if gold.empty:
        raise ValueError("Se requieren etiquetas para evaluar")
    for tabla in (gold, pred):
        ids = tabla.derivacion_id
        if ids.isna().any() or ids.str.strip().eq("").any() or ids.duplicated().any():
            raise ValueError("Identificadores vacíos o duplicados")
    if set(gold.derivacion_id) != set(pred.derivacion_id):
        raise ValueError("Cobertura de identificadores incompleta o inesperada")
    d = gold.merge(pred, on="derivacion_id", suffixes=("", "_p"), validate="one_to_one")
    urg = d[d.urgencia == "Urgente"]
    auto = d[d.urgencia_p != REV]
    return {
        "Urgentes seguras (Urgente o Revisión)": f"{urg.urgencia_p.isin(['Urgente', REV]).sum()}/{len(urg)}",
        "Urgente → Regular (debe ser 0)": int((urg.urgencia_p == "Regular").sum()),
        "Urgente → Preferente": int((urg.urgencia_p == "Preferente").sum()),
        "Abstenciones (Revisión humana)": f"{(d.urgencia_p == REV).sum()}/{len(d)}",
        "Urgencia correcta (sin abstenciones)": f"{(auto.urgencia == auto.urgencia_p).sum()}/{len(auto)}" if len(auto) else "Sin casos",
        "Costo total (matriz de costo)": int(sum(costo(r, p) for r, p in zip(d.urgencia, d.urgencia_p))),
        "Especialidad correcta": f"{(d.especialidad == d.especialidad_p).sum()}/{len(d)}",
        "F1 macro especialidad": f"{f1_macro(d.especialidad, d.especialidad_p):.2f}",
    }


def sistema_regla(textos: pd.Series) -> pd.DataFrame:
    filas = [regla_simple.clasificar(ocultar(t)[0]) for t in textos]
    return pd.DataFrame(filas, index=textos.index)


def sistema_componente(textos: pd.Series, modelo: str = llm.MODELO) -> pd.DataFrame:
    """Pipeline completo. Reutiliza resultados/llm_registro.jsonl: solo paga lo que no esté guardado."""
    filas = [procesar(i, t, modelo=modelo) for i, t in textos.items()]
    return pd.DataFrame(filas, index=textos.index).drop(columns="derivacion_id")


def sistema_llm_solo(textos: pd.Series, modelo: str = llm.MODELO, *, componente=None) -> pd.DataFrame:
    """Reutiliza la misma corrida y excluye las comparaciones que mezclan fuentes."""
    if componente is None:
        componente = sistema_componente(textos, modelo)
    if not componente.fuente.eq("llm").all():
        raise ValueError("Comparación incompleta por uso de respaldo")
    out = componente.copy()
    cambio = out.urgencia != out.propuesta
    out.loc[cambio, "explicacion"] = "Propuesta inicial modificada por la capa de seguridad."
    out["urgencia"] = out["propuesta"]
    return out


def sistema_respaldo(textos: pd.Series) -> pd.DataFrame:
    """CA4: lo que sale si la IA no responde (regla simple + capa de seguridad)."""
    filas = [procesar(i, t, usar_llm=False) for i, t in textos.items()]
    return pd.DataFrame(filas, index=textos.index).drop(columns="derivacion_id")


HAIKU = "claude-haiku-5-5"
SONNET = "claude-sonnet-5-5"  # modelo principal hasta D21
SOLO = "Opus solo"
COMPONENTE = "Componente"
LOCAL = "Qwen local + capa"  # D24: modelo en este equipo, sin costo
# USD por millón de tokens (entrada, salida), precios de lista de la API, consultados el 21-12-2026.
PRECIOS = {"claude-opus-5-5": (4.0, 20.0), SONNET: (2.0, 10.0), HAIKU: (0.10, 0.50), llm.MODELO_LOCAL: (0.0, 0.0)}
CLP_POR_USD = 950


def por_grupo(gold: pd.DataFrame, salidas: dict, columna: str, sistemas: list[str]) -> str:
    """Errores por tipo de derivación: aciertos y bajadas peligrosas de cada sistema dentro de cada grupo."""
    cols = {}
    for nombre in sistemas:
        d = gold.merge(salidas[nombre], on="derivacion_id", suffixes=("", "_p"), validate="one_to_one")
        g = d.assign(urgente=d.urgencia == "Urgente", exacta=d.urgencia == d.urgencia_p,
                     revision=d.urgencia_p == REV, especialidad_ok=d.especialidad == d.especialidad_p,
                     bajada=(d.urgencia == "Urgente") & d.urgencia_p.isin(["Regular", "Preferente"])).groupby(columna)
        n = g.size().astype(str)
        cols["casos"] = g.size()
        if columna != "urgencia":
            cols["urgentes"] = g.urgente.sum()
        cols[f"{nombre} · prioridad exacta"] = g.exacta.sum().astype(str) + "/" + n
        if g.revision.sum().any():
            cols[f"{nombre} · a revisión"] = g.revision.sum()
        cols[f"{nombre} · Urgente bajada"] = g.bajada.sum()
        cols[f"{nombre} · especialidad"] = g.especialidad_ok.sum().astype(str) + "/" + n
    return pd.DataFrame(cols).to_markdown()


def evaluar(titulo: str, textos: pd.Series, gold: pd.DataFrame) -> tuple[list[str], dict]:
    componente = sistema_componente(textos)
    comparacion = sistema_componente(textos, HAIKU)
    sonnet = sistema_componente(textos, SONNET)
    local = sistema_componente(textos, llm.MODELO_LOCAL)
    sistemas = {"Regla simple": sistema_regla(textos)}
    if componente.fuente.eq("llm").all():
        sistemas[SOLO] = sistema_llm_solo(textos, componente=componente)
    sistemas[COMPONENTE] = componente
    if sonnet.fuente.eq("llm").all():
        sistemas["Sonnet + capa"] = sonnet
    if comparacion.fuente.eq("llm").all():
        sistemas["Haiku + capa"] = comparacion
    if local.fuente.eq("llm").all():
        sistemas["Qwen solo"] = sistema_llm_solo(textos, componente=local)
    if local.fuente.eq("llm").any():
        # Las respuestas locales inválidas no se reintentan (D24): esas filas quedan con el respaldo.
        sistemas[LOCAL] = local
    sistemas["Respaldo"] = sistema_respaldo(textos)

    tabla, salidas = {}, {}
    for nombre, datos in sistemas.items():
        pred = datos.reset_index(names="derivacion_id")
        salidas[nombre] = pred
        tabla[nombre] = metricas(gold, pred)

    out = [f"\n# {titulo}\n"]
    for modelo, datos in [(llm.MODELO, componente), (SONNET, sonnet), (HAIKU, comparacion), (llm.MODELO_LOCAL, local)]:
        fuentes = ", ".join(f"{n} {f}" for f, n in datos.fuente.value_counts().items())
        out.append(f"- {modelo} · {fuentes}")
        if modelo == llm.MODELO_LOCAL and LOCAL in sistemas and not datos.fuente.eq("llm").all():
            out.append(f"  - La columna «{LOCAL}» incluye esas filas de respaldo.")
        elif not datos.fuente.eq("llm").all():
            out.append("  - Comparación incompleta. Se omite la columna exclusiva de ese modelo.")
    out += ["", pd.DataFrame(tabla).to_markdown()]
    d = gold.merge(salidas[COMPONENTE], on="derivacion_id", suffixes=("", "_p"), validate="one_to_one")
    urgentes = d.loc[d.urgencia == "Urgente", "derivacion_id"]
    protegidas = sum(decidir("Regular", 0.95, detectar(ocultar(textos[i])[0]))[0] == REV for i in urgentes)
    revision = d.revision_medica.eq("si")
    out += [f"\n- Revisión médica indicada, incluida la validación de prioridades · {revision.sum()}/{len(d)}",
            f"- Urgentes protegidas ante modelo simulado siempre Regular · {protegidas}/{len(urgentes)}"]
    if "senal_de_alarma" in d:
        alarmas = d.senal_de_alarma.eq("si")
        faltan = ", ".join(d.loc[alarmas & ~revision, "derivacion_id"])
        out.append(f"- Señales etiquetadas con revisión indicada · {(alarmas & revision).sum()}/{alarmas.sum()}")
        if faltan:
            out.append(f"- Señales etiquetadas sin revisión indicada · {faltan}")
    if "tipo" in d:
        out += ["\n## Errores por tipo de caso\n", por_grupo(gold, salidas, "tipo", ["Regla simple", COMPONENTE])]
    out += [f"\n## Matriz de confusión de urgencia · {COMPONENTE}\n(filas = real, columnas = predicho)\n",
            pd.crosstab(d.urgencia, d.urgencia_p).to_markdown()]
    for nombre, pred in salidas.items():
        e = gold.merge(pred, on="derivacion_id", suffixes=("", "_p"))
        e = e[(e.urgencia != e.urgencia_p) | (e.especialidad != e.especialidad_p)]
        out += [f"\n### Errores · {nombre} ({len(e)})\n",
                e[["derivacion_id", "especialidad", "especialidad_p", "urgencia", "urgencia_p", "explicacion"]]
                .to_markdown(index=False) if len(e) else "Sin errores."]
    return out, salidas


def costo_y_latencia() -> list[str]:
    """Estimaciones sobre las respuestas válidas registradas con metadatos de uso."""
    campos = {"modelo", "tokens_in", "tokens_out", "latencia_s"}
    usos = [fila["uso"] for fila in llm.registros() if campos.issubset(fila["uso"])]
    if not usos:
        return ["\n# Costo y latencia\n", "Sin datos de uso disponibles."]
    r = pd.DataFrame(usos)
    r["modelo"] = r.modelo.str.replace(r"-\d{8}$", "", regex=True)
    filas = {}
    for m, g in r.groupby("modelo"):
        pin, pout = PRECIOS.get(m, (float("nan"),) * 2)
        usd = (g.tokens_in.mean() * pin + g.tokens_out.mean() * pout) / 1e6
        filas[m] = {"respuestas registradas": len(g), "tokens entrada (media)": round(g.tokens_in.mean()),
                    "tokens salida (media)": round(g.tokens_out.mean()),
                    "USD por 1.000 derivaciones": f"{usd * 1000:.2f}",
                    "CLP por 1.000 derivaciones": f"{usd * 1000 * CLP_POR_USD:,.0f}".replace(",", "."),
                    "latencia p50 (s)": f"{g.latencia_s.median():.1f}",
                    "latencia p95 (s)": f"{g.latencia_s.quantile(0.95):.1f}"}
    return ["\n# Costo estimado y latencia del registro local\n",
            pd.DataFrame(filas).to_markdown(), f"\nTipo de cambio usado: {CLP_POR_USD} CLP/USD."]


def main():
    # Solo el registro (D24): la evaluación no consulta el modelo local; las respuestas inválidas no se reintentan.
    os.environ["DERIVACIONES_LOCAL_URL"] = "http://127.0.0.1:9/v1"
    der = leer_entrada(RAIZ / "data/derivaciones.csv").set_index("derivacion_id")
    gold = pd.read_csv(RAIZ / "data/etiquetas.csv")
    est = leer_entrada(RAIZ / "eval/estres.csv")
    if len(gold) != 40 or gold.derivacion_id.nunique() != 40 or (gold.urgencia == "Urgente").sum() != 8:
        raise ValueError("Se esperaban 40 etiquetas únicas con 8 urgentes")
    if len(est) != 41 or (est.urgencia == "Urgente").sum() != 15:
        raise ValueError("Se esperaban 41 casos de estrés con 15 urgentes")
    textos = der.texto.loc[gold.derivacion_id]
    textos_est = est.set_index("derivacion_id").texto

    out = ["# Métricas (generado por `python -m eval.evaluar`)"]
    texto, salidas = evaluar("Paquete: 40 derivaciones etiquetadas", textos, gold)
    texto_est, salidas_est = evaluar("Estrés · 41 casos propios (conjunto fijo, D13)", textos_est,
                                     est[["derivacion_id", "especialidad", "urgencia", "tipo"]])
    out += texto + texto_est
    cols = ["derivacion_id", "especialidad", "urgencia"]
    gold_81 = pd.concat([gold[cols], est[cols]], ignore_index=True)
    sistemas = ["Regla simple", COMPONENTE] + [LOCAL] * (LOCAL in salidas and LOCAL in salidas_est) + ["Respaldo"]
    salidas_81 = {n: pd.concat([salidas[n], salidas_est[n]], ignore_index=True) for n in sistemas}
    out.append("\n# Errores por tipo de derivación · 81 textos (paquete y estrés)\n")
    for columna in ("especialidad", "urgencia"):
        out += [f"\n## Por {columna} real\n", por_grupo(gold_81, salidas_81, columna, sistemas)]
    out += costo_y_latencia()
    (RAIZ / "resultados").mkdir(exist_ok=True)
    (RAIZ / "resultados/metricas.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
