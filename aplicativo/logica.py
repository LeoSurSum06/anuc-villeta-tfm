"""Lógica del aplicativo: une los módulos del núcleo (BKT, políticas, OPTW, RAG, simulador).

Todo el estado vive en memoria (SQLite ``:memory:``). Al cerrar el programa no queda ningún dato
de ninguna persona. Esta clase no conoce HTTP: el servidor solo traduce peticiones a llamadas.
"""
import random
import secrets
import threading
import time
from pathlib import Path

import numpy as np

from adaptativo import config
from adaptativo.bkt import bkt_update
from adaptativo.entorno import simular
from adaptativo.perfiles import generar_perfiles
from api.bd import BD
from api.servicios import ServicioAdaptativo
from rag.ajustes import AjustesRAG
from rag.asistente import AsistenteRAG
from rag.corpus import cargar_corpus
from rag.embeddings import EmbedderTFIDF
from rag.generador import GeneradorExtractivo
from rag.indice import IndiceMemoria
from rag.nli import VerificadorLexico
from rutas.optw import generar_instancia, resolver_exacto, resolver_heuristica, puntuacion_ruta

from . import __version__
from .contenidos import CONTENIDO, ITEM_C4, ITEM_C7, AVISO_DEMO

RAIZ = Path(__file__).resolve().parent
LIMITE_PERSONAS = 50            # tope de personas en memoria: evita crecimiento sin límite
LIMITE_TEXTO = 400              # máximo de caracteres de una consulta al asistente
POLITICAS = ["secuencia_fija", "aleatoria", "reglas_expertas", "epsilon_greedy", "oraculo",
             "linucb", "thompson"]
NOMBRES_POLITICA = {
    "secuencia_fija": "Secuencia fija", "aleatoria": "Aleatoria", "reglas_expertas": "Reglas expertas",
    "epsilon_greedy": "ε-greedy", "oraculo": "Oráculo", "linucb": "LinUCB", "thompson": "Thompson lineal"}
PUNTOS = ["Trapiche", "Cañaduzal", "Hornilla", "Mirador", "Cafetal", "Quebrada", "Huerta",
          "Sala de degustación", "Vivero", "Establo", "Cacaotal", "Mirador del río"]


class ErrorUso(ValueError):
    """Error de entrada del usuario: se devuelve como 400 con un mensaje legible."""


def _entero(valor, minimo, maximo, nombre):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor != int(valor):
        raise ErrorUso(f"{nombre} debe ser un número entero")
    v = int(valor)
    if not minimo <= v <= maximo:
        raise ErrorUso(f"{nombre} debe estar entre {minimo} y {maximo}")
    return v


class Aplicativo:
    def __init__(self, semilla=0):
        self.bd = BD(":memory:")
        self.servicio = ServicioAdaptativo(self.bd, "reglas_expertas", semilla, f"aplicativo-{__version__}")
        self.rng = random.Random(semilla)
        self.pendientes = {}            # codigo -> actividad pendiente (con el orden barajado)
        self.historial = {}             # codigo -> lista de eventos de la sesión
        self.bloqueo = threading.Lock()
        self.trabajos = {}              # id -> estado de una simulación en segundo plano
        aj = AjustesRAG(palabras_min=20, palabras_max=120, solapamiento=10,
                        umbral_abstencion=0.15, umbral_nli=0.5)
        self.asistente = AsistenteRAG(EmbedderTFIDF(), IndiceMemoria(), GeneradorExtractivo(),
                                      VerificadorLexico(), aj)
        self.version_corpus = self.asistente.indexar(cargar_corpus(str(RAIZ / "corpus_demo")))
        self.n_fragmentos = len(self.asistente.indice.fragmentos)

    # ------------------------------------------------------------------ información
    def info(self):
        return {"version": __version__, "aviso": AVISO_DEMO, "labores": config.LABORES,
                "edades": config.EDADES, "competencias": config.COMPETENCIAS,
                "competencias_labor": {l: [f"C{k + 1}" for k in ks] for l, ks in config.COMPETENCIAS_LABOR.items()},
                "escenarios": config.ESCENARIOS, "politicas": [{"id": p, "nombre": NOMBRES_POLITICA[p]} for p in POLITICAS],
                "puntos": PUNTOS, "corpus": {"version": self.version_corpus, "fragmentos": self.n_fragmentos},
                "diagnostico": [self._item_publico(ITEM_C7), self._item_publico(ITEM_C4)]}

    @staticmethod
    def _item_publico(item):
        return {"pregunta": item[0], "opciones": sorted(item[1], key=lambda s: hash(s) % 7919)}

    # ------------------------------------------------------------------ perfil
    def registrar(self, d):
        labor = d.get("labor")
        edad = d.get("edad")
        if labor not in config.LABORES or edad not in config.EDADES:
            raise ErrorUso("Labor o rango de edad no válidos")
        lectura = _entero(d.get("lectura", 1), 0, 2, "El nivel de lectura") if "lectura" in d else 1
        voz = bool(d.get("voz", False))
        if len(self.bd.con.execute("SELECT codigo FROM personas").fetchall()) >= LIMITE_PERSONAS:
            raise ErrorUso("Se alcanzó el máximo de perfiles de demostración; reinicie el aplicativo")
        p0 = [0.25] * config.K
        respuestas = d.get("diagnostico") or []
        if not isinstance(respuestas, list) or len(respuestas) > 2:
            raise ErrorUso("El diagnóstico tiene dos preguntas como máximo")
        s, g, t = (config.BKT_DEFECTO[x] for x in ("s", "g", "t"))
        for item, k, resp in zip((ITEM_C7, ITEM_C4), (6, 3), respuestas):
            if resp in item[1]:
                p0[k] = float(bkt_update(0.25, resp == item[1][0], s, g, t))
        codigo = self.servicio.registrar(labor, edad, lectura, voz, p0)
        self.historial[codigo] = []
        return self.estado(codigo)

    def _persona(self, codigo):
        if not isinstance(codigo, str) or len(codigo) != 12:
            raise ErrorUso("Perfil no válido")
        p = self.bd.persona(codigo)
        if p is None:
            raise ErrorUso("El perfil no existe: regístrese de nuevo")
        return p

    def estado(self, codigo):
        p = self._persona(codigo)
        labor = {f"C{k + 1}" for k in config.COMPETENCIAS_LABOR[p["labor"]]}
        return {"codigo": codigo, "labor": p["labor"], "edad": p["edad"], "voz": bool(p["voz"]),
                "sesiones": p["sesiones"],
                "competencias": [{"id": f"C{i + 1}", "nombre": n, "p": round(float(p["p_dominio"][i]), 4),
                                  "practicas": int(p["conteo"][i]), "de_labor": f"C{i + 1}" in labor,
                                  "dominada": p["p_dominio"][i] >= config.DOMINIO}
                                 for i, n in enumerate(config.COMPETENCIAS)],
                "historial": self.historial.get(codigo, [])[-12:]}

    # ------------------------------------------------------------------ actividades
    def siguiente(self, codigo):
        with self.bloqueo:
            p = self._persona(codigo)
            a = self.servicio.siguiente_actividad(codigo)
            k = config.ACCIONES[a["accion"]][0]
            contenido = CONTENIDO[k]
            act = {**a, "aviso": AVISO_DEMO}
            tipo, dif = a["tipo"], a["dificultad"]
            niv = config.DIFICULTADES.index(dif)
            # Toda actividad termina en una comprobación breve: el modelo BKT necesita una
            # respuesta correcta o incorrecta para actualizar el dominio estimado.
            q, opciones, explicacion = contenido["preguntas"][niv]
            orden = list(range(3))
            self.rng.shuffle(orden)
            act["pregunta"] = q
            act["opciones"] = [opciones[i] for i in orden]
            if tipo == "microleccion":
                act["texto"] = contenido["leccion"]
            elif tipo == "caso_practico":
                act["texto"] = contenido["caso"]
                act["pista"] = contenido["leccion"]
            elif tipo == "repaso_espaciado":
                act["texto"] = "Repaso: " + contenido["leccion"].split(". ")[0] + "."
            else:
                act["texto"] = ""
            self.pendientes[codigo] = {"accion": a["accion"], "correcta": orden.index(0),
                                       "explicacion": explicacion}
            act["motivo"] = self._motivo(p, k, tipo)
            return act

    @staticmethod
    def _motivo(p, k, tipo):
        if k == config.C7 and p["p_dominio"][config.C7] < config.UMBRAL_C7:
            return "Regla de seguridad: las señales de alarma (C7) tienen prioridad hasta superar 0,60."
        if p["conteo"][k] == 0:
            return "Competencia de su labor que aún no ha practicado."
        return "La política de reglas expertas elige la competencia de su labor con menor dominio."

    def responder(self, codigo, d):
        with self.bloqueo:
            self._persona(codigo)
            pend = self.pendientes.pop(codigo, None)
            if pend is None:
                raise ErrorUso("No hay una actividad pendiente")
            completada = bool(d.get("completada", True))
            correcta, texto = None, ""
            if completada:
                eleccion = _entero(d.get("opcion"), 0, 2, "La opción")
                correcta = eleccion == pend["correcta"]
                texto = ("Correcto. " if correcta else "Todavía no. ") + pend["explicacion"]
            res = self.servicio.registrar_respuesta(codigo, pend["accion"], correcta, completada)
            k = config.ACCIONES[pend["accion"]][0]
            self.historial.setdefault(codigo, []).append({
                "competencia": f"C{k + 1}", "tipo": config.ACCIONES[pend["accion"]][1],
                "resultado": "omitida" if not completada else ("acierto" if correcta else ("fallo" if correcta is False else "vista")),
                "recompensa": round(res["recompensa"], 3)})
            return {"correcta": correcta, "explicacion": texto, "recompensa": round(res["recompensa"], 4),
                    "dominada": res["dominada"], "estado": self.estado(codigo)}

    def borrar(self, codigo):
        with self.bloqueo:
            self._persona(codigo)
            self.bd.borrar_persona(codigo)
            self.pendientes.pop(codigo, None)
            self.historial.pop(codigo, None)
            return {"borrado": True}

    # ------------------------------------------------------------------ rutas
    def ruta(self, d):
        n = _entero(d.get("n_puntos", 8), 4, 12, "El número de puntos")
        semilla = _entero(d.get("semilla", 3), 0, 999, "La finca")
        t_max = _entero(d.get("minutos", 180), 60, 360, "El tiempo disponible")
        ritmo = {"lento": 2.0, "normal": 3.0, "rapido": 4.0}.get(d.get("ritmo", "normal"))
        if ritmo is None:
            raise ErrorUso("Ritmo no válido")
        cerrados = d.get("cerrados", [])
        if not isinstance(cerrados, list) or any(not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < n for i in cerrados):
            raise ErrorUso("Puntos cerrados no válidos")
        inst = generar_instancia(n, semilla)
        inst.t_max = float(t_max)
        inst.ventana[0, 1] = inst.ventana[-1, 1] = float(t_max)
        inst.ventana[1:-1, 1] = np.minimum(inst.ventana[1:-1, 1], t_max)
        inst.velocidad_kmh = ritmo
        for i in cerrados:
            inst.ventana[i + 1] = [0.0, -1.0]       # ventana vacía: no se puede visitar
        t0 = time.perf_counter()
        r_h, _ = resolver_heuristica(inst)
        dt_h = time.perf_counter() - t0
        t0 = time.perf_counter()
        r_e, _ = resolver_exacto(inst)
        dt_e = time.perf_counter() - t0
        pt_h, pt_e = float(puntuacion_ruta(inst, r_h)), float(puntuacion_ruta(inst, r_e))
        T = inst.tiempos()
        paradas, t, ant = [], 0.0, 0
        for j in r_h[1:-1]:
            llegada = t + (inst.duracion[ant] if ant else 0) + T[ant, j]
            inicio = max(llegada, inst.ventana[j, 0])
            paradas.append({"punto": j - 1, "nombre": PUNTOS[j - 1], "llegada": round(float(inicio), 1),
                            "duracion": float(inst.duracion[j]), "interes": float(inst.puntuacion[j])})
            t, ant = inicio, j
        fin = t + inst.duracion[ant] + T[ant, n + 1] if paradas else 0.0
        puntos = [{"i": i, "nombre": PUNTOS[i], "x": float(inst.coords[i + 1, 0]), "y": float(inst.coords[i + 1, 1]),
                   "interes": float(inst.puntuacion[i + 1]), "duracion": float(inst.duracion[i + 1]),
                   "cerrado": i in cerrados} for i in range(n)]
        return {"puntos": puntos, "paradas": paradas, "regreso": round(float(fin), 1), "t_max": t_max,
                "puntaje": pt_h, "puntaje_optimo": pt_e,
                "brecha": 0.0 if pt_e == 0 else round(100 * (pt_e - pt_h) / pt_e, 2),
                "ms_heuristica": round(1000 * dt_h, 2), "ms_exacto": round(1000 * dt_e, 2)}

    # ------------------------------------------------------------------ asistente
    def preguntar(self, d):
        texto = d.get("consulta")
        if not isinstance(texto, str) or not texto.strip():
            raise ErrorUso("Escriba una pregunta")
        if len(texto) > LIMITE_TEXTO:
            raise ErrorUso(f"La pregunta no puede pasar de {LIMITE_TEXTO} caracteres")
        traza = []
        with self.bloqueo:
            r = self.asistente.responder(texto.strip(), traza)
        return {"tipo": r.tipo, "texto": r.texto, "similitud": round(float(r.similitud_max), 3),
                "citas": [{"documento": c.documento, "seccion": c.seccion, "version": getattr(c, "version", "")}
                          if hasattr(c, "documento") else c for c in (r.citas or [])],
                "eliminadas": list(r.afirmaciones_eliminadas or []), "traza": traza,
                "version_indice": r.version_indice}

    # ------------------------------------------------------------------ simulación
    def lanzar_simulacion(self, d):
        esc = d.get("escenario", "E1")
        if esc not in config.ESCENARIOS:
            raise ErrorUso("Escenario no válido")
        pols = d.get("politicas") or ["reglas_expertas", "aleatoria"]
        if not isinstance(pols, list) or not pols or any(p not in POLITICAS for p in pols):
            raise ErrorUso("Políticas no válidas")
        n = _entero(d.get("n_por_estrato", 2), 1, 3, "Los perfiles por estrato")
        rondas = _entero(d.get("rondas", 100), 20, 150, "Las rondas")
        semilla = _entero(d.get("semilla", 0), 0, 999, "La semilla")
        with self.bloqueo:
            if sum(1 for j in self.trabajos.values() if j["estado"] == "corriendo") >= 1:
                raise ErrorUso("Ya hay una simulación en marcha")
            if len(self.trabajos) > 20:
                self.trabajos = dict(list(self.trabajos.items())[-10:])
            jid = secrets.token_hex(6)
            self.trabajos[jid] = {"estado": "corriendo", "hechas": 0, "total": len(pols), "resultados": []}
        threading.Thread(target=self._simular, args=(jid, esc, list(dict.fromkeys(pols)), n, rondas, semilla),
                         daemon=True).start()
        return {"id": jid}

    def _simular(self, jid, esc, pols, n, rondas, semilla):
        try:
            perfiles = generar_perfiles(n, esc, semilla)
            self.trabajos[jid]["total"] = len(pols)
            for p in pols:
                t0 = time.perf_counter()
                m = simular(perfiles, esc, semilla, p, n_rondas=rondas)
                self.trabajos[jid]["resultados"].append(
                    {"politica": p, "nombre": NOMBRES_POLITICA[p], "segundos": round(time.perf_counter() - t0, 2),
                     **{k: round(float(v), 4) for k, v in m.items()}})
                self.trabajos[jid]["hechas"] += 1
            self.trabajos[jid]["perfiles"] = len(perfiles)
            self.trabajos[jid]["estado"] = "terminado"
        except Exception as e:      # el mensaje técnico no se expone al navegador
            self.trabajos[jid]["estado"] = "error"
            self.trabajos[jid]["error"] = type(e).__name__

    def consultar_simulacion(self, jid):
        j = self.trabajos.get(jid)
        if j is None:
            raise ErrorUso("Simulación no encontrada")
        return j
