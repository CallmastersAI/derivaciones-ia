"""La demo publicada debe ser fiel al repositorio: mismo código, mismas cifras, sin datos personales."""
import json
import re
from pathlib import Path

from demo import construir
from src.pii import ocultar

DEMO = Path(construir.DEMO)


def test_python_del_navegador_es_copia_exacta_de_src():
    for nombre in construir.MODULOS:
        assert (DEMO / "py" / "src" / nombre).read_bytes() == (construir.RAIZ / "src" / nombre).read_bytes(), nombre


def test_datos_de_la_demo_estan_al_dia_con_resultados():
    assert json.loads((DEMO / "datos.json").read_text(encoding="utf-8")) == construir.datos()


def test_textos_mostrados_no_tienen_datos_personales():
    d = construir.datos()
    for caso in d["paquete"] + d["estres"]:
        assert ocultar(caso["texto"])[1] == [], caso["id"]
    # Solo los ejemplos del «Pruébalo» llevan su texto original, con datos ficticios para ver el ocultamiento.
    assert [e["id"] for e in d["ejemplos"]] == construir.EJEMPLOS


def test_cifras_fijas_de_la_portada_coinciden_con_metricas():
    d = construir.datos()
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    texto = re.sub(r"<[^>]+>", "", html)

    def celda(conjunto, medida, columna):
        t = d["tablas"][conjunto]
        fila = next(f for f in t["filas"] if f["medida"].startswith(medida))
        return fila["valores"][t["columnas"].index(columna)]

    assert f"{celda('paquete', 'Urgentes seguras', 'Componente')}urgencias del paquete" in texto
    assert f"protege {celda('paquete', 'Urgentes seguras', 'Regla simple')}" in texto
    assert celda("paquete", "Urgente → Regular", "Componente") == celda("estres", "Urgente → Regular", "Componente") == "0"
    regla = [int(celda(c, "Urgente → Regular", "Regla simple")) for c in ("paquete", "estres")]
    assert f"deja {sum(regla)} como Regular: {regla[0]} del paquete y {regla[1]} de los casos propios" in texto
    assert f"{celda('paquete', 'Urgencia correcta', 'Componente')}prioridades correctas" in texto
    assert f"Regla simple: {celda('paquete', 'Urgencia correcta', 'Regla simple')}" in texto
    assert f"Opus sin la capa: {celda('paquete', 'Urgencia correcta', 'Opus solo')}" in texto

    costo = d["tablas"]["costo"]
    opus = {f["medida"]: f["valores"][costo["columnas"].index("claude-opus-5-5")] for f in costo["filas"]}
    usd = float(opus["USD por 1.000 derivaciones"]) / 1000
    assert f"${usd * 950:.1f}".replace(".", ",") in texto
    assert f"USD {usd:.4f}".replace(".", ",") in texto
    assert f"Mediana de {opus['latencia p50 (s)'].replace('.', ',')} s" in texto
