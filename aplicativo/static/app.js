"use strict";
(() => {
  const CSRF = document.querySelector('meta[name="csrf"]').content;
  const NS = "http://www.w3.org/2000/svg";
  const $ = (id) => document.getElementById(id);
  const estado = { codigo: null, info: null, actividad: null, trabajo: null, temporizador: null };

  // ---- utilidades de DOM: nunca se inserta HTML, solo nodos de texto -----------------------
  function h(tag, attrs, ...hijos) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "texto") el.textContent = v; else if (v !== false && v != null) el.setAttribute(k, v);
    }
    for (const c of hijos.flat()) if (c != null) el.append(c);
    return el;
  }
  function s(tag, attrs, ...hijos) {
    const el = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) { if (k === "texto") el.textContent = v; else el.setAttribute(k, v); }
    for (const c of hijos.flat()) if (c != null) el.append(c);
    return el;
  }
  const vaciar = (el) => { while (el.firstChild) el.removeChild(el.firstChild); };
  const fmt = (x, d = 2) => Number(x).toLocaleString("es-CO", { minimumFractionDigits: d, maximumFractionDigits: d });

  async function api(ruta, cuerpo) {
    const op = cuerpo === undefined ? { method: "GET" }
      : { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF": CSRF }, body: JSON.stringify(cuerpo) };
    const r = await fetch(ruta, op);
    const d = await r.json().catch(() => ({ error: "Respuesta no válida" }));
    if (!r.ok) throw new Error(d.error || "Error");
    return d;
  }
  function avisar(el, msg) {
    el.hidden = false; el.className = "resultado mal"; el.textContent = msg;
  }

  // ---- navegación ----------------------------------------------------------------------------
  function mostrar() {
    const sec = (location.hash || "#perfil").slice(1);
    const valida = document.querySelector(`section[data-sec="${CSS.escape(sec)}"]`) ? sec : "perfil";
    document.querySelectorAll("section[data-sec]").forEach((e) => { e.hidden = e.dataset.sec !== valida; });
    document.querySelectorAll(".lomo nav a").forEach((a) => {
      if (a.dataset.sec === valida) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
  }
  window.addEventListener("hashchange", mostrar);

  $("tema").addEventListener("click", () => {
    const r = document.documentElement, noche = r.dataset.tema !== "noche";
    r.dataset.tema = noche ? "noche" : "dia";
    $("tema").setAttribute("aria-pressed", String(noche));
    $("tema").textContent = noche ? "Modo día" : "Modo noche";
    try { localStorage.setItem("tema", r.dataset.tema); } catch (e) { /* opcional */ }
  });
  try { if (localStorage.getItem("tema") === "noche") $("tema").click(); } catch (e) { /* opcional */ }

  // ---- perfil --------------------------------------------------------------------------------
  function llenarSelect(el, valores) { valores.forEach((v) => el.append(h("option", { value: v, texto: v }))); }

  function pintarDominio(est) {
    const cont = $("barras"); vaciar(cont);
    $("vacio-perfil").hidden = true; $("ley-dominio").hidden = false; $("borrar").hidden = false;
    est.competencias.forEach((c) => {
      const pista = h("div", { class: "pista" + (c.de_labor ? "" : " ajena"), role: "img",
        "aria-label": `${c.id}: dominio estimado ${fmt(c.p)}` });
      const barra = h("i"); barra.style.width = `${Math.round(c.p * 100)}%`;
      const m1 = h("u"); m1.style.left = "60%"; const m2 = h("u", { class: "largo" }); m2.style.left = "95%";
      pista.append(barra, m1, m2);
      cont.append(h("div", { class: "comp" + (c.dominada ? " dom" : "") },
        h("b", { texto: c.id }), pista, h("span", { class: "val", texto: fmt(c.p) }),
        h("span", { class: "nom", texto: c.nombre + (c.practicas ? ` · ${c.practicas} prácticas` : "") })));
    });
    pintarHistorial(est.historial);
  }
  function pintarHistorial(hist) {
    const ol = $("historial"); vaciar(ol);
    [...hist].reverse().forEach((e) => ol.append(h("li", {},
      h("span", { texto: `${e.competencia} · ${e.tipo.replace("_", " ")}` }),
      h("span", { class: e.resultado === "acierto" ? "ok" : e.resultado === "fallo" ? "no" : "", texto: `${e.resultado} · r=${fmt(e.recompensa, 2)}` }))));
  }

  $("f-perfil").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const f = ev.target;
    const diag = [0, 1].map((i) => { const c = document.querySelector(`#diag input[name="d${i}"]:checked`); return c ? c.value : ""; });
    try {
      const est = await api("/api/registrar", { labor: f.labor.value, edad: f.edad.value, lectura: Number(f.lectura.value),
        voz: f.voz.checked, diagnostico: diag });
      estado.codigo = est.codigo;
      try { sessionStorage.setItem("codigo", est.codigo); } catch (e) { /* opcional */ }
      pintarDominio(est); $("siguiente").disabled = false; $("vacio-act").textContent = "Perfil creado. Pida la primera actividad.";
      location.hash = "#perfil";
    } catch (e) { alert(e.message); }
  });
  $("borrar").addEventListener("click", async () => {
    if (!estado.codigo || !confirm("Se borrará el perfil y su historial de este equipo. ¿Continuar?")) return;
    await api("/api/borrar", { codigo: estado.codigo }).catch(() => {});
    estado.codigo = null; vaciar($("barras")); $("vacio-perfil").hidden = false; $("ley-dominio").hidden = true;
    $("borrar").hidden = true; $("siguiente").disabled = true; $("act-cuerpo").hidden = true; vaciar($("historial"));
    try { sessionStorage.removeItem("codigo"); } catch (e) { /* opcional */ }
  });

  // ---- práctica ------------------------------------------------------------------------------
  $("siguiente").addEventListener("click", async () => {
    try {
      const a = await api("/api/siguiente", { codigo: estado.codigo });
      estado.actividad = a;
      $("vacio-act").hidden = true; $("act-cuerpo").hidden = false; $("resultado").hidden = true;
      const tipos = { microleccion: "Microlección", caso_practico: "Caso práctico", pregunta_evaluacion: "Pregunta de evaluación", repaso_espaciado: "Repaso espaciado" };
      $("act-meta").textContent = `${tipos[a.tipo]} · ${a.dificultad} · ${a.formato === "audio" ? "audio" : "texto"}`;
      $("act-comp").textContent = `${a.competencia} ${a.nombre_competencia}`;
      $("act-motivo").textContent = a.motivo;
      $("act-texto").textContent = a.texto; $("act-texto").hidden = !a.texto;
      $("act-pista").hidden = !a.pista; if (a.pista) $("act-pista-t").textContent = a.pista;
      $("act-pregunta").textContent = a.pregunta;
      const op = $("opciones"); vaciar(op);
      a.opciones.forEach((t, i) => op.append(h("label", { class: "opcion" }, h("input", { type: "radio", name: "opcion", value: String(i), required: "" }), h("span", { texto: t }))));
      $("enviar").disabled = false; $("omitir").disabled = false; $("siguiente").disabled = true;
      $("escuchar").hidden = !("speechSynthesis" in window);
      $("act-comp").focus?.();
    } catch (e) { alert(e.message); }
  });
  $("escuchar").addEventListener("click", () => {
    const a = estado.actividad; if (!a || !("speechSynthesis" in window)) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance([a.texto, a.pregunta, ...a.opciones].filter(Boolean).join(". "));
    u.lang = "es-CO"; u.rate = 0.95; speechSynthesis.speak(u);
  });
  async function enviar(completada) {
    const r = document.querySelector("#opciones input:checked");
    try {
      const d = await api("/api/responder", { codigo: estado.codigo, completada, opcion: r ? Number(r.value) : 0 });
      const res = $("resultado"); res.hidden = false; res.className = "resultado" + (d.correcta === false ? " mal" : "");
      res.textContent = completada ? `${d.explicacion} Recompensa: ${fmt(d.recompensa, 2)}.` + (d.dominada ? " Competencia dominada." : "") : "Actividad omitida: la política lo registra como abandono.";
      $("enviar").disabled = true; $("omitir").disabled = true; $("siguiente").disabled = false;
      pintarDominio(d.estado);
    } catch (e) { alert(e.message); }
  }
  $("f-resp").addEventListener("submit", (ev) => { ev.preventDefault(); enviar(true); });
  $("omitir").addEventListener("click", () => enviar(false));

  // ---- rutas ---------------------------------------------------------------------------------
  function pintarCerrados() {
    const n = Number($("f-ruta").n_puntos.value) || 8, fs = $("cerrados"); const marcados = new Set([...fs.querySelectorAll("input:checked")].map((i) => Number(i.value)));
    [...fs.querySelectorAll("label")].forEach((l) => l.remove());
    for (let i = 0; i < Math.min(Math.max(n, 4), 12); i++)
      fs.append(h("label", { class: "casilla" }, h("input", { type: "checkbox", value: String(i), checked: marcados.has(i) ? "" : false }), h("span", { texto: estado.info.puntos[i] })));
  }
  $("f-ruta").n_puntos.addEventListener("change", pintarCerrados);
  $("f-ruta").addEventListener("submit", async (ev) => {
    ev.preventDefault(); const f = ev.target;
    try {
      const d = await api("/api/ruta", { semilla: Number(f.semilla.value), n_puntos: Number(f.n_puntos.value), minutos: Number(f.minutos.value),
        ritmo: f.ritmo.value, cerrados: [...document.querySelectorAll("#cerrados input:checked")].map((i) => Number(i.value)) });
      dibujarRuta(d);
    } catch (e) { alert(e.message); }
  });
  function dibujarRuta(d) {
    $("vacio-ruta").hidden = true; $("plano").hidden = false; $("ruta-datos").hidden = false;
    const X = (x) => 40 + x * 230, Y = (y) => 385 - y * 230, svg = $("plano"); vaciar(svg);
    for (let k = 0; k <= 1.5; k += 0.5) {
      svg.append(s("line", { x1: X(k), x2: X(k), y1: Y(0), y2: Y(1.5), class: "rej" }),
        s("line", { x1: X(0), x2: X(1.5), y1: Y(k), y2: Y(k), class: "rej" }),
        s("text", { x: X(k), y: Y(0) + 18, "text-anchor": "middle", texto: `${fmt(k, 1)} km` }));
    }
    const orden = d.paradas.map((p) => p.punto), pos = (i) => [X(d.puntos[i].x), Y(d.puntos[i].y)];
    const pts = [[X(0), Y(0)], ...orden.map(pos), [X(0), Y(0)]];
    svg.append(s("polyline", { points: pts.map((p) => p.join(",")).join(" "), class: "ruta-linea" }));
    svg.append(s("rect", { x: X(0) - 8, y: Y(0) - 8, width: 16, height: 16, class: "entrada" }), s("text", { x: X(0) + 14, y: Y(0) - 10, texto: "Entrada y salida" }));
    d.puntos.forEach((p) => {
      const [x, y] = pos(p.i), n = orden.indexOf(p.i) + 1;
      const g = s("g", {}, s("title", { texto: `${p.nombre}: interés ${p.interes}, estancia ${p.duracion} min${p.cerrado ? ", cerrado hoy" : ""}` }),
        s("circle", { cx: x, cy: y, r: 13, class: "pt" + (n ? " on" : "") + (p.cerrado ? " cerrado" : "") }));
      if (n) g.append(s("text", { x, y: y + 4, "text-anchor": "middle", class: "num", texto: String(n) }));
      g.append(s("text", { x: x + 17, y: y + 4, texto: p.nombre + (p.cerrado ? " (cerrado)" : "") }));
      svg.append(g);
    });
    $("ruta-resumen").textContent = `Puntaje ${fmt(d.puntaje, 0)} de ${fmt(d.puntaje_optimo, 0)} posibles (brecha ${fmt(d.brecha)} %). Regreso a los ${fmt(d.regreso, 0)} min de ${d.t_max}. Heurística ${fmt(d.ms_heuristica)} ms; exacto ${fmt(d.ms_exacto)} ms.`;
    const tb = $("ruta-filas"); vaciar(tb);
    d.paradas.forEach((p, i) => tb.append(h("tr", {}, h("td", { texto: String(i + 1) }), h("td", { texto: p.nombre }), h("td", { texto: fmt(p.llegada, 0) }), h("td", { texto: fmt(p.duracion, 0) }), h("td", { texto: fmt(p.interes, 0) }))));
    if (!d.paradas.length) tb.append(h("tr", {}, h("td", { colspan: "5", texto: "Con ese tiempo no cabe ninguna visita." })));
  }

  // ---- asistente -----------------------------------------------------------------------------
  const EJEMPLOS = ["¿Cómo guardo los agroquímicos?", "¿Qué hago si me pica una abeja?", "Mi compañero se desmayó en el cañaduzal",
    "¿Qué dosis de ibuprofeno me tomo?", "¿Cuál es el precio de la panela hoy?", "Si llueve fuerte en el sendero, ¿qué hago?"];
  EJEMPLOS.forEach((t) => $("ejemplos").append(h("li", {}, h("button", { type: "button", texto: t }))));
  $("ejemplos-b").addEventListener("click", () => { $("ejemplos").hidden = !$("ejemplos").hidden; });
  $("ejemplos").addEventListener("click", (ev) => { const b = ev.target.closest("button"); if (b) { $("consulta").value = b.textContent; $("f-asistente").requestSubmit(); } });
  $("f-asistente").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      const d = await api("/api/preguntar", { consulta: $("consulta").value });
      const r = $("respuesta"); r.hidden = false; r.className = "respuesta " + d.tipo; vaciar(r);
      const nombres = { respuesta: "Respuesta con citas", abstencion: "Abstención", emergencia: "Emergencia", derivacion: "Derivación" };
      r.append(h("span", { class: "tipo", texto: nombres[d.tipo] || d.tipo }), h("p", { texto: d.texto }));
      d.citas.forEach((c) => r.append(h("p", { class: "cita", texto: `[${c.n}] ${c.documento} · ${c.seccion}` })));
      if (d.eliminadas.length) r.append(h("p", { class: "cita", texto: `Afirmaciones descartadas por falta de respaldo: ${d.eliminadas.length}` }));
      $("vacio-traza").hidden = true; const ol = $("traza"); vaciar(ol);
      d.traza.forEach((e) => {
        const li = h("li", { class: /activado|se abstiene/.test(e.resultado) ? "alto" : "" }, h("b", { texto: `${e.etapa}: ${e.resultado}` }));
        if (e.similitud_max != null) li.append(h("small", { texto: `Similitud máxima ${fmt(e.similitud_max, 3)}` + (e.umbral != null ? ` frente al umbral ${fmt(e.umbral, 2)}` : "") }));
        (e.fragmentos || []).forEach((f) => li.append(h("small", { texto: `${f.documento} · ${f.seccion} (${fmt(f.similitud, 3)})` })));
        (e.afirmaciones || []).forEach((a) => li.append(h("small", { texto: `${a.apoyada ? "Apoyada" : "Descartada"} (${fmt(a.puntaje, 2)}): ${a.texto}` })));
        ol.append(li);
      });
    } catch (e) { alert(e.message); }
  });

  // ---- simulación ----------------------------------------------------------------------------
  const METRICAS = [
    ["recompensa_eval", "Recompensa de evaluación", "Mayor es mejor", true, 3],
    ["regret", "Arrepentimiento acumulado", "Menor es mejor", false, 2],
    ["frac_80", "Fracción con dominio amplio (≥ 80 % de competencias)", "Mayor es mejor", true, 2],
    ["pasos_c7", "Rondas hasta dominar las señales de alarma (C7)", "Menor es mejor", false, 1],
  ];
  function grafico(res, [clave, titulo, nota, , dec]) {
    const W = 520, fila = 30, izq = 150, alto = res.length * fila + 12, max = Math.max(...res.map((r) => r[clave]), 1e-9);
    const svg = s("svg", { viewBox: `0 0 ${W} ${alto}`, role: "img", "aria-label": `${titulo}: ${res.map((r) => `${r.nombre} ${fmt(r[clave], dec)}`).join("; ")}` });
    res.forEach((r, i) => {
      const y = 6 + i * fila, w = Math.max((r[clave] / max) * (W - izq - 70), 1);
      svg.append(s("g", {}, s("title", { texto: `${r.nombre}: ${fmt(r[clave], dec)}` }),
        s("text", { x: izq - 8, y: y + 16, "text-anchor": "end", texto: r.nombre + (r.politica === "oraculo" ? " (ref.)" : "") }),
        s("rect", { x: izq, y, width: w, height: 20, class: r.politica === "reglas_expertas" ? "b2" : "b1" }),
        s("text", { x: izq + w + 6, y: y + 15, texto: fmt(r[clave], dec) })));
    });
    return h("figure", { class: "grafico" }, h("h4", { texto: titulo }), h("p", { texto: nota + (clave === "recompensa_eval" ? ". La barra de reglas expertas va en otro color." : "") }), svg);
  }
  function pintarSim(j) {
    $("vacio-sim").hidden = true; const g = $("graficos"); vaciar(g);
    METRICAS.forEach((m) => g.append(grafico(j.resultados, m)));
    const t = $("tabla-sim"); t.hidden = false; vaciar(t);
    const cols = [["nombre", "Política"], ["recompensa_eval", "Recompensa"], ["regret", "Arrepent."], ["pasos_c7", "Rondas C7"], ["frac_80", "Frac. 80 %"], ["calibracion", "Calibración"], ["violaciones", "Violaciones"]];
    t.append(h("table", { class: "tabla sim" }, h("caption", { texto: `Métricas con ${j.perfiles} perfiles sintéticos` }),
      h("thead", {}, h("tr", {}, cols.map(([, n]) => h("th", { scope: "col", texto: n })))),
      h("tbody", {}, j.resultados.map((r) => h("tr", {}, cols.map(([k]) => h("td", { texto: k === "nombre" ? r[k] : fmt(r[k], k === "violaciones" ? 0 : 3) })))))));
  }
  async function sondear(id) {
    try {
      const j = await api(`/api/simulacion?id=${encodeURIComponent(id)}`);
      $("progreso").textContent = j.estado === "corriendo" ? `Simulando… ${j.hechas} de ${j.total} políticas` : j.estado === "terminado" ? `Terminado: ${j.resultados.length} políticas.` : "La simulación falló.";
      if (j.estado === "corriendo") { estado.temporizador = setTimeout(() => sondear(id), 600); return; }
      $("lanzar").disabled = false; if (j.estado === "terminado") pintarSim(j);
    } catch (e) { $("lanzar").disabled = false; $("progreso").textContent = e.message; }
  }
  $("f-sim").addEventListener("submit", async (ev) => {
    ev.preventDefault(); const f = ev.target;
    const pols = [...document.querySelectorAll("#politicas input:checked")].map((i) => i.value);
    if (!pols.length) { $("progreso").textContent = "Elija al menos una política."; return; }
    $("lanzar").disabled = true; $("progreso").textContent = "Iniciando…";
    try {
      const { id } = await api("/api/simular", { escenario: f.escenario.value, politicas: pols, n_por_estrato: Number(f.n_por_estrato.value), rondas: Number(f.rondas.value), semilla: Number(f.semilla.value) });
      sondear(id);
    } catch (e) { $("lanzar").disabled = false; $("progreso").textContent = e.message; }
  });

  // ---- arranque ------------------------------------------------------------------------------
  (async () => {
    const info = estado.info = await api("/api/info");
    $("aviso").textContent = info.aviso;
    llenarSelect($("labor"), info.labores); llenarSelect($("edad"), info.edades);
    info.diagnostico.forEach((q) => { const fs = $("diag"); fs.append(h("p", { class: "nota", texto: q.pregunta }));
      q.opciones.forEach((o) => fs.append(h("label", { class: "opcion" }, h("input", { type: "radio", name: "d" + info.diagnostico.indexOf(q), value: o }), h("span", { texto: o })))); });
    Object.entries(info.escenarios).forEach(([k, v]) => $("escenario").append(h("option", { value: k, texto: `${k} · ${v}` })));
    info.politicas.forEach((p) => $("politicas").append(h("label", { class: "casilla" }, h("input", { type: "checkbox", value: p.id, checked: ["reglas_expertas", "aleatoria", "secuencia_fija"].includes(p.id) ? "" : false }), h("span", { texto: p.nombre }))));
    pintarCerrados(); mostrar();
    try { const c = sessionStorage.getItem("codigo"); if (c) { const est = await api(`/api/estado?codigo=${encodeURIComponent(c)}`); estado.codigo = c; pintarDominio(est); $("siguiente").disabled = false; } } catch (e) { /* sin perfil previo */ }
  })().catch(() => { document.body.append(h("p", { class: "aviso", texto: "No se pudo conectar con el aplicativo. Ciérrelo y ábralo de nuevo." })); });
})();
