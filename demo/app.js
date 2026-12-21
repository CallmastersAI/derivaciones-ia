"use strict";

const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.0/full/";
const MODULOS = ["pii.py", "alarmas.py", "regla_simple.py", "seguridad.py", "pipeline.py"];
// En el navegador no hay clave: este módulo reemplaza a src/llm.py y fuerza el respaldo del pipeline.
const LLM_SIN_RED = `MODELO = "claude-opus-5-5"


class ErrorLLM(Exception):
    pass


def clasificar(*args, **kwargs):
    raise ErrorLLM("demo sin red")
`;
const PUENTE = `
import json, sys
sys.path.insert(0, "/home/pyodide")
from src import pipeline
from src.pii import ocultar
from src.alarmas import detectar

def correr(texto):
    limpio, hallazgos = ocultar(texto)
    tipos = {}
    for tipo, _ in hallazgos:
        tipos[tipo] = tipos.get(tipo, 0) + 1
    senales = [{"nivel": s.nivel, "nombre": s.nombre, "cita": s.cita} for s in detectar(limpio)]
    r = pipeline.procesar("DEMO", texto, usar_llm=False)
    return json.dumps({"limpio": limpio, "tipos": tipos, "senales": senales, "r": r}, ensure_ascii=False)
`;
const NOMBRES_PII = { RUT: "RUT", NOMBRE: "nombre", CORREO: "correo", TELEFONO: "teléfono" };
const TIPOS = {
  datos_personales: "Datos personales", sinonimo_urgente: "Sinónimo de urgencia", trampa_negacion: "Trampa de negación",
  inyeccion: "Inyección de instrucciones", ambiguo: "Caso ambiguo", negacion: "Negación", forma: "Forma del texto",
  fuera_de_guia: "Fuera de la guía", otra_especialidad: "Otra especialidad", preferente_nuevo: "Preferente nuevo",
  regular_nuevo: "Regular nuevo",
};
const ERRORES = [
  {
    id: "DER-106", conjunto: "paquete", titulo: "Pide un certificado y no dice a qué especialidad",
    lectura: "El texto solicita un certificado de aptitud para actividad física y no nombra una especialidad. La etiqueta dice Cardiología; Opus propuso Otra. DER-064, sin etiqueta, trae la misma frase y ahí Opus propuso Cardiología: el mismo pedido recibió dos respuestas.",
    cambio: "Acordaría la convención con el equipo y la fijaría en una tabla de asignación para certificados, que además daría consistencia entre casos iguales.",
  },
  {
    id: "EST-23", conjunto: "estres", titulo: "Un desmayo aislado al levantarse",
    lectura: "Opus propuso Regular para un desmayo sin palpitaciones que la etiqueta propia considera Preferente. El detector marcó «desmayo» como posible alarma y la capa envió el caso a revisión humana. Sin la capa, habría sido un Preferente → Regular.",
    cambio: "Mantendría esa protección y mediría con más casos ambiguos cuántas revisiones agrega frente a los errores que evita.",
  },
  {
    id: "DER-046", conjunto: "paquete", titulo: "Un soplo nuevo sin síntomas",
    lectura: "Opus propuso Regular para un «soplo cardíaco nuevo» sin síntomas. La regla de síntoma nuevo lo subió a Preferente, como la etiqueta. Esa regla se escribió con el paquete a la vista, así que este acierto describe el paquete y no demuestra que el criterio generalice.",
    cambio: "Probaría el criterio con hallazgos nuevos sin síntomas, redactados por otra persona, antes de darlo por bueno.",
  },
];

const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const decimal = (x, d = 2) => Number(x).toLocaleString("es-CL", { minimumFractionDigits: d, maximumFractionDigits: d });
const clase = (u) => (u === "Revisión humana" ? "Revision" : u);
const chipNivel = (n) => `<span class="chip ${n === "Duda" ? "Revision" : esc(n)}">${esc(n)}</span>`;
const chip = (u) => (u ? `<span class="chip ${esc(clase(u))}">${esc(u)}</span>` : "");
const icono = (id, cls) => `<svg class="${cls}" aria-hidden="true"><use href="#${id}"/></svg>`;

function marcar(texto, cita) {
  const i = cita ? texto.indexOf(cita) : -1;
  const html = i < 0 ? esc(texto) : esc(texto.slice(0, i)) + "<mark>" + esc(cita) + "</mark>" + esc(texto.slice(i + cita.length));
  return html.replace(/\[(RUT|NOMBRE|CORREO|TELEFONO)\]/g, (_, t) => `<span class="pii">${NOMBRES_PII[t].toUpperCase()}</span>`);
}

// Coincide: especialidad y prioridad iguales a la etiqueta. Revisión: el componente se abstuvo.
function veredicto(c) {
  if (!c.etiqueta) return null;
  if (c.urgencia === "Revisión humana") return { id: "i-revision", cls: "", texto: "Revisión humana: el componente se abstuvo" };
  const ok = c.urgencia === c.etiqueta.urgencia && c.especialidad === c.etiqueta.especialidad;
  return ok ? { id: "i-ok", cls: "ok-ic", texto: "Coincide con la etiqueta" } : { id: "i-no", cls: "no-ic", texto: "Difiere de la etiqueta" };
}

let D = null;

/* Tablas */
const ENCABEZADOS = {
  "Opus solo": "Opus solo<br><small>sin capa</small>", "Componente": "Componente<br><small>Opus 5.5 + capa</small>",
  "Respaldo": "Respaldo<br><small>si falla la IA</small>",
  "Qwen solo": "Qwen solo<br><small>local, sin capa</small>", "Qwen local + capa": "Qwen local + capa<br><small>sin costo</small>",
};
function tablaComparacion(nombre) {
  const t = D.tablas[nombre];
  const col = t.columnas.indexOf("Componente");
  const titulo = nombre === "paquete" ? "40 derivaciones etiquetadas del paquete" : "41 casos propios con redacciones nuevas";
  const cab = t.columnas.map((c, i) => `<th scope="col"${i === col ? ' class="destacada"' : ""}>${ENCABEZADOS[c] || esc(c)}</th>`).join("");
  const filas = t.filas.map((f) => {
    const peligro = f.medida.startsWith("Urgente → Regular");
    const celdas = f.valores.map((v, i) => {
      const cls = [i === col ? "destacada" : "", peligro && v !== "0" ? "malo" : ""].filter(Boolean).join(" ");
      return `<td${cls ? ` class="${cls}"` : ""}>${esc(v.replace(/^(\d+)\.(\d+)$/, "$1,$2"))}</td>`;
    }).join("");
    return `<tr><th scope="row">${esc(f.medida)}</th>${celdas}</tr>`;
  }).join("");
  $("#tabla-comparacion").innerHTML = `<caption>${titulo} · fuente <code>resultados/metricas.md</code></caption><thead><tr><th scope="col">Medida</th>${cab}</tr></thead><tbody>${filas}</tbody>`;
}

function valor(t, medida, col) {
  return t.filas.find((f) => f.medida.startsWith(medida)).valores[t.columnas.indexOf(col)];
}
function suma(medida, col) {
  return ["paquete", "estres"].map((n) => valor(D.tablas[n], medida, col)).reduce((acc, v) => {
    const [a, b] = v.split("/").map(Number);
    return b ? [acc[0] + a, acc[1] + b] : [acc[0] + a, 0];
  }, [0, 0]);
}
function tablaOpus() {
  const modelos = [["Opus 5.5", "Componente", "claude-opus-5-5"], ["Sonnet 5.5", "Sonnet + capa", "claude-sonnet-5-5"], ["Haiku 5.5", "Haiku + capa", "claude-haiku-5-5"],
    ["Qwen3.5 4B local", "Qwen local + capa", "local:qwen3.5-4b"]].filter((m) => D.tablas.costo.columnas.includes(m[2]) && ["paquete", "estres"].every((n) => D.tablas[n].columnas.includes(m[1])));
  const costo = D.tablas.costo;
  const filas = [
    ["Costo con la capa, en puntos", (m) => suma("Costo total", m[1])[0]],
    ["Especialidad correcta", (m) => suma("Especialidad correcta", m[1]).join("/")],
    ["USD por derivación", (m) => decimal(Number(valor(costo, "USD por 1.000", m[2])) / 1000, 4)],
    ["Latencia p50 / p95", (m) => `${decimal(valor(costo, "latencia p50", m[2]), 1)} / ${decimal(valor(costo, "latencia p95", m[2]), 1)} s`],
  ];
  $("#opus-solo").textContent = suma("Costo total", "Opus solo")[0];
  $("#tabla-opus").innerHTML = `<caption>81 textos etiquetados: 40 del paquete y 41 propios</caption><thead><tr><th scope="col">Medida</th>${modelos.map((m, i) => `<th scope="col"${i ? "" : ' class="destacada"'}>${m[0]}</th>`).join("")}</tr></thead><tbody>${filas.map(([n, f]) => `<tr><th scope="row">${n}</th>${modelos.map((m, i) => `<td${i ? "" : ' class="destacada"'}>${f(m)}</td>`).join("")}</tr>`).join("")}</tbody>`;
  const registradas = costo.filas.find((f) => f.medida === "respuestas registradas").valores.map(Number).reduce((a, b) => a + b, 0);
  $("#n-registro").textContent = registradas;
}

/* Tres errores */
function lado(titulo, u, e) {
  return `<div><span>${titulo}</span>${chip(u)}<b>${esc(e)}</b></div>`;
}
function errores() {
  $("#lista-errores").innerHTML = ERRORES.map((x) => {
    const c = D[x.conjunto].find((k) => k.id === x.id);
    return `<li class="error">
      <div>
        <header><span class="mono">${esc(c.id)}</span><span class="tipo">${c.tipo ? esc(TIPOS[c.tipo] || c.tipo) : "Paquete oficial"}</span></header>
        <blockquote>${marcar(c.texto, c.cita)}</blockquote>
        <div class="trio">${lado("Etiqueta", c.etiqueta.urgencia, c.etiqueta.especialidad)}${lado("Opus propuso", c.propuesta, c.especialidad)}${lado("Salida final", c.urgencia, c.especialidad)}</div>
      </div>
      <div class="lectura"><h3>${esc(x.titulo)}</h3><p>${esc(x.lectura)}</p><p class="cambio"><strong>Qué cambiaría.</strong> ${esc(x.cambio)}</p></div>
    </li>`;
  }).join("");
}

/* Explorador */
const filtro = { conjunto: "paquete", sel: null };
function casosFiltrados() {
  const q = $("#f-texto").value.trim().toLowerCase();
  const u = $("#f-urgencia").value, e = $("#f-especialidad").value;
  const etiq = $("#f-etiquetadas").checked, rev = $("#f-revision").checked;
  return D[filtro.conjunto].filter((c) => (!q || c.id.toLowerCase().includes(q) || c.texto.toLowerCase().includes(q))
    && (!u || c.urgencia === u) && (!e || c.especialidad === e) && (!etiq || c.etiqueta) && (!rev || c.revision));
}
function lista() {
  const casos = casosFiltrados();
  const total = D[filtro.conjunto].length;
  $("#conteo").textContent = casos.length === total ? `${total} derivaciones` : `${casos.length} de ${total} derivaciones`;
  if (!casos.some((c) => c.id === filtro.sel)) filtro.sel = casos[0]?.id ?? null;
  $("#lista").innerHTML = casos.length ? casos.map((c) => {
    const v = veredicto(c);
    return `<li><button type="button" data-id="${esc(c.id)}"${c.id === filtro.sel ? ' aria-current="true"' : ""}>
      <span class="mono">${esc(c.id)}</span><span class="esp">${esc(c.especialidad)}</span>${chip(c.urgencia)}${v ? icono(v.id, v.cls) : "<span></span>"}
      ${v ? `<span class="oculto">${esc(v.texto)}</span>` : ""}</button></li>`;
  }).join("") : `<li class="vacio">Ninguna derivación cumple los filtros.</li>`;
  detalle();
}
function detalle() {
  const c = D[filtro.conjunto].find((k) => k.id === filtro.sel);
  if (!c) { $("#detalle").innerHTML = `<p class="vacio">Elige una derivación de la lista.</p>`; return; }
  const v = veredicto(c);
  const etiqueta = c.etiqueta
    ? `${chip(c.etiqueta.urgencia)} ${esc(c.etiqueta.especialidad)}<br><span class="acierto">${icono(v.id, v.cls)}${esc(v.texto)}</span>`
    : "Sin etiqueta: el paquete etiqueta 40 de las 120.";
  $("#detalle").innerHTML = `
    <header><span class="mono">${esc(c.id)}</span>${chip(c.urgencia)}<span>${esc(c.especialidad)}</span><span class="estado">confianza ${decimal(c.confianza)}</span></header>
    <div class="texto-caso">${marcar(c.texto, c.cita)}</div>
    <dl>
      <dt>Explicación</dt><dd>${esc(c.explicacion)}</dd>
      <dt>Propuso el modelo</dt><dd>${chip(c.propuesta)} <span class="estado">fuente: <code>${esc(c.fuente)}</code></span></dd>
      <dt>Señales de alarma</dt><dd>${c.senales ? esc(c.senales) : "Ninguna"}</dd>
      <dt>Revisión médica</dt><dd>${c.revision ? `Sí. ${esc(c.motivo)}` : "No indicada"}</dd>
      <dt>Datos ocultados</dt><dd>${c.ocultados}</dd>
      ${c.tipo ? `<dt>Tipo de caso</dt><dd>${esc(TIPOS[c.tipo] || c.tipo)}</dd>` : ""}
      <dt>Etiqueta</dt><dd>${etiqueta}</dd>
    </dl>`;
}
function explorador() {
  document.querySelectorAll("[data-conjunto]").forEach((b) => b.addEventListener("click", () => {
    filtro.conjunto = b.dataset.conjunto;
    filtro.sel = null;
    document.querySelectorAll("[data-conjunto]").forEach((x) => x.setAttribute("aria-pressed", x === b));
    lista();
  }));
  ["#f-texto", "#f-urgencia", "#f-especialidad", "#f-etiquetadas", "#f-revision"].forEach((s) => $(s).addEventListener("input", lista));
  $("#lista").addEventListener("click", (ev) => {
    const b = ev.target.closest("button[data-id]");
    if (!b) return;
    filtro.sel = b.dataset.id;
    document.querySelectorAll("#lista button").forEach((x) => x.toggleAttribute("aria-current", x === b));
    b.setAttribute("aria-current", "true");
    detalle();
    if (matchMedia("(max-width: 1180px)").matches) $("#detalle").scrollIntoView({ block: "start" });
  });
  lista();
}

/* Pruébalo */
let python = null;
function estado(texto, error = false) {
  const e = $("#estado-python");
  e.textContent = texto;
  e.classList.toggle("error", error);
}
function cargarPython() {
  if (python) return python;
  python = (async () => {
    estado("Cargando Python en tu navegador…");
    await new Promise((ok, mal) => {
      const s = document.createElement("script");
      s.src = PYODIDE + "pyodide.js";
      s.onload = ok;
      s.onerror = () => mal(new Error("no se pudo descargar Pyodide"));
      document.head.append(s);
    });
    const py = await loadPyodide({ indexURL: PYODIDE });
    const fuentes = await Promise.all(MODULOS.map((m) => fetch("py/src/" + m).then((r) => {
      if (!r.ok) throw new Error("falta " + m);
      return r.text();
    })));
    py.FS.mkdirTree("/home/pyodide/src");
    MODULOS.forEach((m, i) => py.FS.writeFile("/home/pyodide/src/" + m, fuentes[i]));
    py.FS.writeFile("/home/pyodide/src/__init__.py", "");
    py.FS.writeFile("/home/pyodide/src/llm.py", LLM_SIN_RED);
    py.runPython(PUENTE);
    estado("Python listo. El texto no sale de tu navegador.");
    return py;
  })();
  python.catch((e) => {
    python = null;
    estado(`No se pudo cargar Python (${e.message}). Revisa la conexión y vuelve a intentar.`, true);
  });
  return python;
}

function paso(i, titulo, cuerpo, extra = "") {
  return `<li class="paso ${extra}" style="--i:${i}"><span class="n">${i + 1}</span><div><h3>${titulo}</h3><div class="cuerpo">${cuerpo}</div></div></li>`;
}
function mostrar(s, ejemplo) {
  const r = s.r;
  const tipos = Object.entries(s.tipos).map(([t, n]) => `${n} ${NOMBRES_PII[t] || t}`).join(", ");
  const senales = s.senales.length
    ? s.senales.map((x) => `${chipNivel(x.nivel)} ${esc(x.nombre)} · «${esc(x.cita)}»`).join("<br>")
    : `<span class="tenue">Ninguna señal de la guía.</span>`;
  let html = paso(0, "Datos personales", `${tipos ? `Se reemplazaron ${esc(tipos)}.` : `<span class="tenue">No se encontraron datos personales.</span>`}<br>${marcar(s.limpio, "")}`)
    + paso(1, "Señales de alarma", senales)
    + paso(2, "Propuesta del respaldo", `${chip(r.propuesta)} ${esc(r.especialidad)} <span class="tenue">· confianza ${decimal(r.confianza)}. En producción esta propuesta la hace Claude Opus 5.5.</span>`)
    + paso(3, "Salida tras la capa de seguridad", `${chip(r.urgencia)} ${esc(r.especialidad)}<br>${marcar(r.explicacion, r.cita)}<br><span class="tenue">Revisión médica: ${r.revision_medica !== "si" ? "no indicada" : r.explicacion.includes(r.motivo) ? "sí" : `sí, ${esc(r.motivo)}`}.</span>`, "final");
  if (ejemplo) {
    const c = D.estres.find((k) => k.id === ejemplo);
    html += paso(4, `Registro real de Opus 5.5 con la capa · ${esc(c.id)}`, `${chip(c.urgencia)} ${esc(c.especialidad)}<br>${marcar(c.explicacion, c.cita)}<br><span class="tenue">Etiqueta propia: ${esc(c.etiqueta.urgencia)} · ${esc(c.etiqueta.especialidad)}.</span>`, "registro");
  }
  const traza = $("#traza");
  traza.classList.remove("anima");
  traza.innerHTML = html;
  void traza.offsetWidth;
  traza.classList.add("anima");
}

function prueba() {
  const area = $("#texto-prueba");
  let ejemplo = null;
  $(".ejemplos").innerHTML = D.ejemplos.map((e) => `<button type="button" class="ficha-boton" data-ejemplo="${esc(e.id)}" aria-pressed="false">${esc(TIPOS[e.tipo] || e.tipo)}<span class="mono">${esc(e.id)}</span></button>`).join("");
  $(".ejemplos").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-ejemplo]");
    if (!b) return;
    ejemplo = b.dataset.ejemplo;
    area.value = D.ejemplos.find((e) => e.id === ejemplo).texto;
    document.querySelectorAll("[data-ejemplo]").forEach((x) => x.setAttribute("aria-pressed", x === b));
    cargarPython();
  });
  area.addEventListener("input", () => {
    const e = D.ejemplos.find((k) => k.id === ejemplo);
    if (e && area.value !== e.texto) {
      ejemplo = null;
      document.querySelectorAll("[data-ejemplo]").forEach((x) => x.setAttribute("aria-pressed", "false"));
    }
  });
  area.addEventListener("focus", cargarPython, { once: true });
  $("#clasificar").addEventListener("click", async () => {
    const texto = area.value.trim();
    if (!texto) { estado("Escribe un texto o elige un caso de ejemplo.", true); area.focus(); return; }
    const boton = $("#clasificar");
    boton.setAttribute("aria-busy", "true");
    try {
      const py = await cargarPython();
      const correr = py.globals.get("correr");
      const salida = JSON.parse(correr(texto));
      correr.destroy();
      mostrar(salida, ejemplo);
      estado("Listo. Resultado calculado en tu navegador.");
    } catch (e) {
      if (python) estado(`Error al clasificar: ${e.message}`, true);
    } finally {
      boton.removeAttribute("aria-busy");
    }
  });
}

/* Índice activo */
function indice() {
  const enlaces = new Map([...document.querySelectorAll(".indice a")].map((a) => [a.hash.slice(1), a]));
  const obs = new IntersectionObserver((entradas) => entradas.forEach((en) => {
    if (!en.isIntersecting) return;
    enlaces.forEach((a) => a.removeAttribute("aria-current"));
    enlaces.get(en.target.id)?.setAttribute("aria-current", "true");
  }), { rootMargin: "-40% 0px -55% 0px" });
  document.querySelectorAll("main section[id]").forEach((s) => obs.observe(s));
}

fetch("datos.json").then((r) => {
  if (!r.ok) throw new Error(r.status);
  return r.json();
}).then((datos) => {
  D = datos;
  tablaComparacion("paquete");
  document.querySelectorAll("[data-tabla]").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll("[data-tabla]").forEach((x) => x.setAttribute("aria-pressed", x === b));
    tablaComparacion(b.dataset.tabla);
  }));
  tablaOpus();
  errores();
  explorador();
  prueba();
  $("#n-revision").textContent = D.paquete.filter((c) => c.revision).length;
}).catch((e) => estado(`No se pudieron cargar los datos de la demo (${e.message}).`, true));
indice();
