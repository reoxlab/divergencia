"""Pruebas del modelo de divergencia (cifras que salen en pantalla)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import modelo


def test_divergencia_fuente():
    """La fuente F=(x, y) mide +2,00 1/s en toda la rejilla."""
    r = modelo.divergencia_rejilla("fuente")
    assert r["media"] == pytest.approx(2.0, abs=1e-9)
    assert r["error_max"] < 1e-9


def test_divergencia_sumidero():
    """El sumidero F=(−x, −y) mide −2,00 1/s en toda la rejilla."""
    r = modelo.divergencia_rejilla("sumidero")
    assert r["media"] == pytest.approx(-2.0, abs=1e-9)
    assert r["error_max"] < 1e-9


def test_divergencia_circulacion_cero():
    """La circulación F=(−y, x) gira con divergencia 0,00 1/s."""
    r = modelo.divergencia_rejilla("circulacion")
    assert r["media"] == pytest.approx(0.0, abs=1e-12)
    assert r["error_max"] < 1e-9


def test_teorema_flujo_entre_area():
    """Flujo neto / área de la cajita = divergencia, en los tres campos."""
    esperado = {"fuente": 2.0, "sumidero": -2.0, "circulacion": 0.0}
    for nombre, valor in esperado.items():
        flujo = modelo.flujo_neto_cajita(nombre, lado=1.0)
        assert flujo / 1.0 == pytest.approx(valor, abs=1e-9)


def test_parcela_crece_mengua_y_se_conserva():
    """La parcela crece en la fuente, mengua en el sumidero y se
    conserva girando en la circulación (0,50 s de advección RK4)."""
    fuente = modelo.parcela("fuente")
    sumidero = modelo.parcela("sumidero")
    circulacion = modelo.parcela("circulacion")
    assert fuente["area_inicial"] == pytest.approx(0.64, abs=1e-12)
    # Analítico: área × e^(divergencia·t) = 0,64·e^(±1) en 0,50 s.
    assert fuente["area_final"] == pytest.approx(0.64 * np.e, rel=1e-6)
    assert sumidero["area_final"] == pytest.approx(0.64 / np.e, rel=1e-6)
    assert circulacion["area_final"] == pytest.approx(0.64, rel=1e-9)


def test_resumen_coherente():
    """El resumen reúne los tres campos con cifras coherentes."""
    r = modelo.resumen()
    assert set(r) == {"fuente", "sumidero", "circulacion"}
    for datos in r.values():
        assert datos["flujo_entre_area_1_s"] == pytest.approx(
            datos["divergencia"]["media"], abs=1e-9
        )
