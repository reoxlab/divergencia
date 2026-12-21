"""Modelo medido del vídeo Reox Lab «divergencia».

Tres campos vectoriales 2D contrastados con Python/NumPy propio:
fuente F=(x, y), sumidero F=(−x, −y) y circulación F=(−y, x).
Coordenadas en metros, velocidad en m/s y divergencia en 1/s.
La divergencia se mide por diferencias finitas centradas, por el
flujo neto a través de una cajita (teorema de la divergencia) y por
el área de una parcela de trazadoras advectada con RK4.
"""
import numpy as np

CAMPOS = ("fuente", "sumidero", "circulacion")


def campo(nombre, x, y):
    """Evalúa un campo vectorial en los puntos (x, y).

    Parámetros: nombre del campo y coordenadas en metros (escalares
    o arreglos NumPy). Devuelve la tupla (u, v) en m/s.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if nombre == "fuente":
        return x, y
    if nombre == "sumidero":
        return -x, -y
    if nombre == "circulacion":
        return -y, x
    raise ValueError(f"campo desconocido: {nombre}")


def divergencia_fd(nombre, x, y, h=1e-4):
    """Divergencia por diferencias finitas centradas en (x, y).

    Parámetros: nombre del campo, punto en metros y paso h en metros.
    Devuelve ∂u/∂x + ∂v/∂y en 1/s (escalar o arreglo).
    """
    dudx = (campo(nombre, x + h, y)[0] - campo(nombre, x - h, y)[0]) / (2 * h)
    dvdy = (campo(nombre, x, y + h)[1] - campo(nombre, x, y - h)[1]) / (2 * h)
    return dudx + dvdy


def divergencia_rejilla(nombre, n=41, lim=2.0):
    """Divergencia medida en una rejilla regular del dominio.

    Parámetros: nombre del campo, n puntos por lado y semilado lim
    en metros. Devuelve dict con media, desviación y máximo error
    absoluto frente a la media, todo en 1/s.
    """
    eje = np.linspace(-lim, lim, n)
    xx, yy = np.meshgrid(eje, eje)
    div = divergencia_fd(nombre, xx, yy)
    return {
        "media": float(div.mean()),
        "desviacion": float(div.std()),
        "error_max": float(np.abs(div - div.mean()).max()),
    }


def _trapecio(valores, eje):
    """Integral por la regla del trapecio compuesta.

    Parámetros: valores integrados y eje en metros. Devuelve la
    integral (m²/s si los valores son velocidad en m/s).
    """
    return float(np.sum((valores[:-1] + valores[1:]) / 2 * np.diff(eje)))


def flujo_neto_cajita(nombre, lado=1.0, n=2001):
    """Flujo neto ∮F·n dl a través de una cajita cuadrada centrada.

    Parámetros: nombre del campo, lado de la cajita en metros y n
    puntos por lado para la regla del trapecio. Devuelve el flujo
    neto en m²/s (positivo si sale más de lo que entra).
    """
    a = lado / 2.0
    s = np.linspace(-a, a, n)
    total = 0.0
    # Lado derecho (n=+x) e izquierdo (n=−x): integran u(a, s) y −u(−a, s).
    total += _trapecio(campo(nombre, np.full_like(s, a), s)[0], s)
    total += _trapecio(-campo(nombre, np.full_like(s, -a), s)[0], s)
    # Lado superior (n=+y) e inferior (n=−y): integran v(s, a) y −v(s, −a).
    total += _trapecio(campo(nombre, s, np.full_like(s, a))[1], s)
    total += _trapecio(-campo(nombre, s, np.full_like(s, -a))[1], s)
    return float(total)


def advectar(nombre, puntos, tiempo, pasos=600):
    """Advecta puntos trazadores con Runge-Kutta 4 clásico.

    Parámetros: nombre del campo, puntos (N, 2) en metros, tiempo
    total en segundos y pasos de integración. Devuelve los puntos
    finales (N, 2) en metros.
    """
    p = np.array(puntos, dtype=float)
    dt = tiempo / pasos
    for _ in range(pasos):
        def velocidad(q):
            """Velocidad del campo en q; devuelve arreglo (N, 2) en m/s."""
            u, v = campo(nombre, q[:, 0], q[:, 1])
            return np.column_stack([u, v])

        k1 = velocidad(p)
        k2 = velocidad(p + dt / 2 * k1)
        k3 = velocidad(p + dt / 2 * k2)
        k4 = velocidad(p + dt * k3)
        p = p + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return p


def area_poligono(puntos):
    """Área de un polígono simple con la fórmula de la lazada.

    Parámetros: puntos (N, 2) en metros, en orden. Devuelve el área
    en m², siempre positiva.
    """
    x = puntos[:, 0]
    y = puntos[:, 1]
    return float(abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2)


def parcela(nombre, lado=0.8, tiempo=0.5):
    """Área de una parcela cuadrada antes y después de advectarla.

    Parámetros: nombre del campo, lado inicial en metros y tiempo
    de advección en segundos. Devuelve dict con área inicial, área
    final, cociente final/inicial y esquinas finales en metros.
    """
    a = lado / 2.0
    esquinas = np.array([[-a, -a], [a, -a], [a, a], [-a, a]], dtype=float)
    finales = advectar(nombre, esquinas, tiempo)
    inicial = area_poligono(esquinas)
    final = area_poligono(finales)
    return {
        "area_inicial": inicial,
        "area_final": final,
        "cociente": final / inicial,
        "esquinas_finales": finales.tolist(),
    }


def resumen():
    """Reúne todas las cifras medidas que muestra el vídeo.

    Sin parámetros. Devuelve un dict serializable con, por campo:
    divergencia en rejilla (1/s), flujo neto en cajita de 1,00 m
    (m²/s), flujo/área (1/s) y áreas de la parcela (m²).
    """
    salida = {}
    for nombre in CAMPOS:
        flujo = flujo_neto_cajita(nombre, lado=1.0)
        salida[nombre] = {
            "divergencia": divergencia_rejilla(nombre),
            "flujo_neto_m2_s": flujo,
            "flujo_entre_area_1_s": flujo / 1.0,
            "parcela": parcela(nombre),
        }
    return salida


if __name__ == "__main__":
    import json

    print(json.dumps(resumen(), indent=2, ensure_ascii=False))
