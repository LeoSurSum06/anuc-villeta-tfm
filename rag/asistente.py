"""Asistente RAG con filtros previos, abstención y verificación (Figura 4.3).

Seis etapas: (1) filtro de señales de alarma, (2) filtro de alcance clínico, (3) recuperación,
(4) umbral de abstención, (5) generación restringida y (6) verificación NLI. Las etapas 1 y 2
se ejecutan fuera del modelo de lenguaje.
"""
import re
from dataclasses import dataclass, field

import numpy as np

from .ajustes import AjustesRAG
from .corpus import fragmentos_aprobados
from .filtros import (MENSAJE_ABSTENCION, MENSAJE_DERIVACION, MENSAJE_EMERGENCIA,
                      detectar_alarma, pide_alcance_clinico)


@dataclass
class Respuesta:
    tipo: str                       # emergencia | derivacion | abstencion | respuesta
    texto: str
    citas: list = field(default_factory=list)     # [{n, documento, seccion, version}]
    similitud_max: float = 0.0
    afirmaciones_eliminadas: list = field(default_factory=list)
    version_indice: str = ""


def _dividir_afirmaciones(texto):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", texto.strip()) if len(s.strip()) > 3]


class AsistenteRAG:
    def __init__(self, embedder, indice, generador, verificador, ajustes=None):
        self.embedder, self.indice = embedder, indice
        self.generador, self.verificador = generador, verificador
        self.aj = ajustes or AjustesRAG()
        self.version_indice = ""

    # --------------------------------------------------------------- indexación
    def indexar(self, documentos):
        """Indexa solo los documentos aprobados y devuelve la versión del índice."""
        frags, version = fragmentos_aprobados(
            documentos, palabras_min=self.aj.palabras_min, palabras_max=self.aj.palabras_max,
            solapamiento=self.aj.solapamiento)
        self.indice.vaciar()
        if frags:
            # el título del documento y de la sección se indexan junto con el texto: ayudan a recuperar
            textos = [f"{f.meta.get('titulo', '')}. {f.seccion}. {f.texto}" for f in frags]
            self.indice.agregar(frags, self.embedder.embed_documentos(textos))
        self.version_indice = version
        return version

    # ------------------------------------------------------------------ consulta
    def responder(self, consulta, traza=None):
        """Responde a una consulta. Si ``traza`` es una lista, se le agrega un registro por
        etapa (nombre, resultado y datos), que el aplicativo usa para mostrar el recorrido."""
        aj = self.aj

        def anotar(etapa, resultado, **datos):
            if traza is not None:
                traza.append({"etapa": etapa, "resultado": resultado, **datos})

        # 1. Filtro de señales de alarma (antes de cualquier otra operación)
        if detectar_alarma(consulta):
            anotar("1. Filtro de alarma", "activado")
            return Respuesta("emergencia", MENSAJE_EMERGENCIA.format(linea=aj.linea_emergencia),
                             version_indice=self.version_indice)
        anotar("1. Filtro de alarma", "sin señales")
        # 2. Filtro de alcance clínico
        if pide_alcance_clinico(consulta):
            anotar("2. Filtro de alcance clínico", "activado")
            return Respuesta("derivacion", MENSAJE_DERIVACION.format(linea=aj.linea_emergencia),
                             version_indice=self.version_indice)
        anotar("2. Filtro de alcance clínico", "dentro del alcance")
        # 3. Recuperación de los k fragmentos más similares
        hallazgos = self.indice.buscar(self.embedder.embed_consulta(consulta), aj.k)
        sim_max = max((s for _, s in hallazgos), default=0.0)
        anotar("3. Recuperación", f"{len(hallazgos)} fragmentos", similitud_max=sim_max,
               fragmentos=[{"documento": f.documento, "seccion": f.seccion, "similitud": s}
                           for f, s in hallazgos])
        # 4. Umbral de abstención
        if not hallazgos or sim_max < aj.umbral_abstencion:
            anotar("4. Umbral de abstención", "se abstiene", similitud_max=sim_max,
                   umbral=aj.umbral_abstencion)
            return Respuesta("abstencion", MENSAJE_ABSTENCION, similitud_max=sim_max,
                             version_indice=self.version_indice)
        anotar("4. Umbral de abstención", "supera el umbral", similitud_max=sim_max,
               umbral=aj.umbral_abstencion)
        frags = [f for f, _ in hallazgos]
        # 5. Generación restringida a los fragmentos
        borrador = self.generador.generar(consulta, frags)
        anotar("5. Generación restringida", "borrador", borrador=borrador)
        if "NO_HAY_INFORMACION" in borrador:
            return Respuesta("abstencion", MENSAJE_ABSTENCION, similitud_max=sim_max,
                             version_indice=self.version_indice)
        # 6. Verificación NLI de cada afirmación frente al fragmento citado
        afirmaciones = _dividir_afirmaciones(borrador)
        conservadas, eliminadas, usadas = [], [], set()
        for i, af in enumerate(afirmaciones):
            citadas = [int(n) for n in re.findall(r"\[(\d+)\]", af) if 1 <= int(n) <= len(frags)]
            limpia = re.sub(r"\s*\[\d+\]", "", af).strip()
            puntajes = [self.verificador.implicacion(frags[n - 1].texto, limpia) for n in citadas]
            apoyada = bool(citadas) and any(v >= aj.umbral_nli for v in puntajes)
            if traza is not None:
                nli = next((e for e in traza if e["etapa"].startswith("6.")), None)
                if nli is None:
                    nli = {"etapa": "6. Verificación NLI", "resultado": "", "afirmaciones": []}
                    traza.append(nli)
                nli["afirmaciones"].append({"texto": limpia, "puntaje": max(puntajes, default=0.0),
                                            "apoyada": apoyada})
            if apoyada:
                conservadas.append(af)
                usadas.update(citadas)
            else:
                eliminadas.append(af)
                if i == 0:      # la afirmación central (la primera) no queda respaldada: abstención
                    return Respuesta("abstencion", MENSAJE_ABSTENCION, similitud_max=sim_max,
                                     afirmaciones_eliminadas=eliminadas, version_indice=self.version_indice)
        if traza is not None:
            for e in traza:
                if e["etapa"].startswith("6."):
                    e["resultado"] = f"{len(conservadas)} conservadas, {len(eliminadas)} eliminadas"
        if not conservadas:
            return Respuesta("abstencion", MENSAJE_ABSTENCION, similitud_max=sim_max,
                             afirmaciones_eliminadas=eliminadas, version_indice=self.version_indice)
        citas = [{"n": n, "documento": frags[n - 1].documento, "seccion": frags[n - 1].seccion,
                  "version": frags[n - 1].version} for n in sorted(usadas)]
        return Respuesta("respuesta", " ".join(conservadas), citas, sim_max, eliminadas, self.version_indice)


def calibrar_umbral(asistente, preguntas_desarrollo, cobertura=0.9):
    """Calibra tau con preguntas de desarrollo DISTINTAS del banco de pruebas.

    ``preguntas_desarrollo`` es una lista de (pregunta, respondible: bool). Devuelve el
    umbral que conserva la ``cobertura`` de las preguntas respondibles (cuantil inferior de su
    similitud máxima) y, de paso, la tasa de preguntas no respondibles que ese umbral deja pasar.
    """
    sims_si, sims_no = [], []
    for q, respondible in preguntas_desarrollo:
        h = asistente.indice.buscar(asistente.embedder.embed_consulta(q), asistente.aj.k)
        s = max((x for _, x in h), default=0.0)
        (sims_si if respondible else sims_no).append(s)
    tau = float(np.quantile(sims_si, 1 - cobertura)) if sims_si else asistente.aj.umbral_abstencion
    falsos = float(np.mean([s >= tau for s in sims_no])) if sims_no else float("nan")
    return tau, falsos
