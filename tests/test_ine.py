import pytest
import responses

from briefing.fuentes import ine
from briefing.fuentes.ine import SinObservaciones

URL = "https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/IPC290750"

# Fixture tomada de una respuesta real de la API (tres meses, Sep-Nov 2026).
FIXTURE = {
    "COD": "IPC290750",
    "Nombre": "Nacional. Índice general. Variación anual. ",
    "Data": [
        {"Fecha": 1788213600000, "FK_Periodo": 9, "Anyo": 2026, "Valor": 4.9},
        {"Fecha": 1790805600000, "FK_Periodo": 10, "Anyo": 2026, "Valor": 4.1},
        {"Fecha": 1793487600000, "FK_Periodo": 11, "Anyo": 2026, "Valor": 4.3},
    ],
}


@responses.activate
def test_ipc_espana_toma_la_ultima_observacion() -> None:
    responses.add(responses.GET, URL, json=FIXTURE, status=200)

    dato = ine.ipc_espana()

    assert dato.valor == 4.3
    assert dato.unidad == "% interanual"
    assert dato.fuente == "INE"
    assert dato.fecha.startswith("2026-11")


@responses.activate
def test_sin_datos_lanza_error_explicito() -> None:
    responses.add(responses.GET, URL, json={"Data": []}, status=200)

    with pytest.raises(SinObservaciones):
        ine.ipc_espana()


@responses.activate
def test_error_http_se_propaga() -> None:
    responses.add(responses.GET, URL, status=503)

    with pytest.raises(Exception):
        ine.ipc_espana()
