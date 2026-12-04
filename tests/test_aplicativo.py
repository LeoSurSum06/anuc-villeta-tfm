"""Pruebas del aplicativo: lógica, seguridad del servidor y flujo completo por HTTP."""
import json
import threading
import time
import urllib.request
import urllib.error

import pytest

from aplicativo.logica import Aplicativo, ErrorUso
from aplicativo.servidor import crear_servidor


@pytest.fixture(scope="module")
def app():
    return Aplicativo()


def test_registro_y_estado(app):
    e = app.registrar({"labor": "Café", "edad": "30-45", "lectura": 1, "voz": False})
    assert len(e["codigo"]) == 12 and len(e["competencias"]) == 14
    assert all(abs(c["p"] - 0.25) < 1e-9 for c in e["competencias"])


def test_diagnostico_ajusta_c7_y_c4(app):
    from aplicativo.contenidos import ITEM_C7, ITEM_C4
    bien = app.registrar({"labor": "Café", "edad": "<30", "diagnostico": [ITEM_C7[1][0], ITEM_C4[1][0]]})
    mal = app.registrar({"labor": "Café", "edad": "<30", "diagnostico": [ITEM_C7[1][1], ITEM_C4[1][1]]})
    p = lambda e, i: e["competencias"][i]["p"]
    assert p(bien, 6) > 0.5 > p(mal, 6) and p(bien, 3) > p(mal, 3)


@pytest.mark.parametrize("d", [{"labor": "x", "edad": "<30"}, {"labor": "Café", "edad": "99"},
                               {"labor": "Café", "edad": "<30", "lectura": 7}])
def test_registro_rechaza_entradas_malas(app, d):
    with pytest.raises(ErrorUso):
        app.registrar(d)


def test_practica_nunca_viola_mascara_y_c7_primero(app):
    e = app.registrar({"labor": "Caña/panela", "edad": "46-60", "lectura": 1, "voz": True})
    cod, vistas = e["codigo"], []
    for i in range(25):
        a = app.siguiente(cod)
        vistas.append(a["competencia"])
        assert a["admisibles"] > 0 and len(a["opciones"]) == 3
        app.responder(cod, {"opcion": 0})
    assert vistas[0] == "C7"                      # regla 1: señales de alarma primero
    assert set(vistas) <= {"C1", "C2", "C3", "C6", "C7"}   # solo competencias de su labor + C7


def test_responder_sin_actividad_pendiente(app):
    e = app.registrar({"labor": "Café", "edad": "<30"})
    with pytest.raises(ErrorUso):
        app.responder(e["codigo"], {"opcion": 0})


def test_borrar_perfil(app):
    e = app.registrar({"labor": "Café", "edad": "<30"})
    app.borrar(e["codigo"])
    with pytest.raises(ErrorUso):
        app.estado(e["codigo"])


def test_ruta_heuristica_cerca_del_optimo_y_respeta_cerrados(app):
    r = app.ruta({"semilla": 3, "n_puntos": 8, "minutos": 180, "cerrados": [0, 1]})
    assert r["puntaje"] <= r["puntaje_optimo"] and r["brecha"] < 10
    assert not {0, 1} & {p["punto"] for p in r["paradas"]}
    assert r["regreso"] <= r["t_max"] + 1e-6


@pytest.mark.parametrize("d", [{"n_puntos": 99}, {"minutos": 1}, {"ritmo": "volando"}, {"cerrados": [50]},
                               {"semilla": 1.5}, {"n_puntos": True}])
def test_ruta_rechaza_parametros(app, d):
    with pytest.raises(ErrorUso):
        app.ruta(d)


def test_asistente_cuatro_comportamientos(app):
    assert app.preguntar({"consulta": "¿Cómo guardo los agroquímicos?"})["tipo"] == "respuesta"
    assert app.preguntar({"consulta": "¿Cuál es el precio de la panela hoy?"})["tipo"] == "abstencion"
    assert app.preguntar({"consulta": "Mi compañero se desmayó"})["tipo"] == "emergencia"
    assert app.preguntar({"consulta": "¿Qué dosis de ibuprofeno me tomo?"})["tipo"] == "derivacion"


def test_asistente_limites(app):
    for c in ("", "   ", "a" * 401, None, 5):
        with pytest.raises(ErrorUso):
            app.preguntar({"consulta": c})


def test_simulacion_en_segundo_plano(app):
    j = app.lanzar_simulacion({"politicas": ["reglas_expertas", "aleatoria"], "rondas": 20})
    for _ in range(100):
        est = app.consultar_simulacion(j["id"])
        if est["estado"] != "corriendo":
            break
        time.sleep(0.1)
    assert est["estado"] == "terminado" and len(est["resultados"]) == 2
    assert all(r["violaciones"] == 0 for r in est["resultados"])


def test_simulacion_rechaza_parametros(app):
    for d in ({"escenario": "E9"}, {"politicas": ["x"]}, {"rondas": 10 ** 6}, {"n_por_estrato": 0}):
        with pytest.raises(ErrorUso):
            app.lanzar_simulacion(d)


# ------------------------------------------------------------------ servidor HTTP
@pytest.fixture(scope="module")
def http():
    srv = crear_servidor(puerto=8791)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:8791"
    srv.shutdown()
    srv.server_close()


def _pedir(url, datos=None, cab=None):
    req = urllib.request.Request(url, data=None if datos is None else json.dumps(datos).encode(),
                                 headers=cab or {}, method="GET" if datos is None else "POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def _token(http):
    html = _pedir(http + "/")[2].decode()
    return html.split('name="csrf" content="')[1].split('"')[0]


def test_cabeceras_de_seguridad(http):
    st, cab, _ = _pedir(http + "/")
    assert st == 200
    assert "script-src 'self'" in cab["Content-Security-Policy"] and "unsafe" not in cab["Content-Security-Policy"]
    assert cab["X-Content-Type-Options"] == "nosniff" and cab["X-Frame-Options"] == "DENY"


def test_host_ajeno_rechazado(http):
    assert _pedir(http + "/api/info", cab={"Host": "malo.example"})[0] == 403


def test_post_exige_csrf_origen_y_json(http):
    cab = {"Content-Type": "application/json"}
    assert _pedir(http + "/api/registrar", {"labor": "Café", "edad": "<30"}, cab)[0] == 403
    assert _pedir(http + "/api/registrar", {"labor": "Café", "edad": "<30"}, {**cab, "X-CSRF": "falso"})[0] == 403
    t = _token(http)
    assert _pedir(http + "/api/registrar", {"labor": "Café", "edad": "<30"}, {**cab, "X-CSRF": t, "Origin": "http://malo.example"})[0] == 403
    assert _pedir(http + "/api/registrar", {"labor": "Café", "edad": "<30"}, {"X-CSRF": t})[0] == 415
    st, _, cuerpo = _pedir(http + "/api/registrar", {"labor": "Café", "edad": "<30"}, {**cab, "X-CSRF": t})
    assert st == 200 and "codigo" in json.loads(cuerpo)


def test_cuerpo_grande_y_estaticos_cerrados(http):
    t = _token(http)
    st = _pedir(http + "/api/preguntar", {"consulta": "a" * 20000}, {"Content-Type": "application/json", "X-CSRF": t})[0]
    assert st == 413
    assert _pedir(http + "/static/../logica.py")[0] == 404
    assert _pedir(http + "/static/app.js")[0] == 200
    assert _pedir(http + "/api/inexistente")[0] == 404


def test_error_de_uso_no_filtra_detalles(http):
    t = _token(http)
    st, _, cuerpo = _pedir(http + "/api/ruta", {"n_puntos": 999}, {"Content-Type": "application/json", "X-CSRF": t})
    assert st == 400 and "Traceback" not in cuerpo.decode()
