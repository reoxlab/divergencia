"""Render Reox Lab «divergencia» (45,0 s, 1080×1920, 30 fps).

Esqueleto de la casa: gancho 0–3 s con bucle abierto, cajita de
flujo neto, fuente, sumidero con código breve 20–24 s, circulación
que cumple el bucle (gira con divergencia cero), teorema, veredicto
36–42 s y tarjeta de suscripción solo al final. Logo v2 en cabecera
desde el fotograma 0, español, coma decimal, cifras de modelo.py.
Música: pista ACE-Step 1.5 propia en assets/ (45,000 s).
"""
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import modelo

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21)
VINO = (128, 0, 30)
DORADO = (204, 167, 87)
BLANCO = (245, 242, 238)
GRIS = (178, 172, 164)
PANEL = (26, 24, 31)
CIAN = (96, 214, 230)
ROSA = (244, 130, 168)
VERDE = (128, 224, 164)
RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "divergencia-9x16-v100.mp4"
PORTADA = RAIZ / "divergencia-portada.png"
MOSAICO = RAIZ / "mosaico.png"
MUSICA = RAIZ / "assets" / "divergencia-ace-step-45s.wav"
RES = modelo.resumen()
COLORES = {"fuente": CIAN, "sumidero": ROSA, "circulacion": VERDE}
ETIQUETAS = {"fuente": "FUENTE", "sumidero": "SUMIDERO", "circulacion": "CIRCULACIÓN"}
FORMULAS = {"fuente": "F = (x, y)", "sumidero": "F = (−x, −y)",
            "circulacion": "F = (−y, x)"}
_cache = {}
_rng = np.random.default_rng(20270625)
# Semillas de trazadoras: anillo interior para la fuente, exterior
# para el sumidero y disco para la circulación, con fases propias.
_ang = _rng.uniform(0, 2 * math.pi, 150)
_rad = _rng.uniform(0.12, 0.55, 150)
SEM_FUENTE = np.column_stack([_rad * np.cos(_ang), _rad * np.sin(_ang)])
_ang = _rng.uniform(0, 2 * math.pi, 150)
_rad = _rng.uniform(1.15, 2.05, 150)
SEM_SUMIDERO = np.column_stack([_rad * np.cos(_ang), _rad * np.sin(_ang)])
_ang = _rng.uniform(0, 2 * math.pi, 150)
_rad = _rng.uniform(0.25, 2.0, 150)
SEM_CIRC = np.column_stack([_rad * np.cos(_ang), _rad * np.sin(_ang)])
FASES = _rng.uniform(0, 1, 150)
PANEL_XY = (80, 392, 1000, 1312)  # panel principal 920×920
LIM = 2.2  # semilado del dominio en metros


def fuente(tam, peso="Bold"):
    """Montserrat del tamaño/peso pedidos, con caché.

    Parámetros: tam en px y peso. Devuelve un ImageFont reutilizable.
    """
    clave = (tam, peso)
    if clave not in _cache:
        ruta = Path.home() / ".fonts" / "Montserrat-Variable.ttf"
        if not ruta.exists():
            ruta = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        f = ImageFont.truetype(str(ruta), tam)
        try:
            f.set_variation_by_name(peso)
        except Exception:
            pass
        _cache[clave] = f
    return _cache[clave]


def coma(valor, decimales=2, signo=False):
    """Formatea con coma decimal y menos tipográfico.

    Parámetros: valor, decimales y si se fuerza el signo +.
    Devuelve texto, p. ej. «+2,00» o «−2,00».
    """
    texto = f"{valor:.{decimales}f}".replace(".", ",").replace("-", "−")
    if signo and valor > 0.004:
        texto = "+" + texto
    return texto


def texto(d, xy, cadena, tam, color=BLANCO, peso="Bold", ancla="ma"):
    """Escribe una línea con la fuente de marca.

    Parámetros: dibujo, posición, cadena, tamaño, color, peso y
    ancla PIL. Sin retorno.
    """
    d.text(xy, cadena, font=fuente(tam, peso), anchor=ancla, fill=color)


def ancho_texto(cadena, tam, peso="Bold"):
    """Ancho en px de una cadena con la fuente de marca.

    Parámetros: cadena, tamaño y peso. Devuelve el ancho en px.
    """
    caja = fuente(tam, peso).getbbox(cadena)
    return caja[2] - caja[0]


def cargar_logo(tam=116):
    """Logo v2 circuito dorado recortado en círculo con anillo.

    Parámetros: lado en px. Devuelve imagen RGBA lista para pegar.
    """
    ruta = RAIZ / "assets" / "logo-v2.png"
    salida = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    if ruta.exists():
        logo = Image.open(ruta).convert("RGB").resize((tam, tam))
        mascara = Image.new("L", (tam, tam), 0)
        ImageDraw.Draw(mascara).ellipse([2, 2, tam - 2, tam - 2], fill=255)
        salida.paste(logo, (0, 0), mascara)
    d = ImageDraw.Draw(salida)
    d.ellipse([2, 2, tam - 3, tam - 3], outline=DORADO + (255,), width=3)
    return salida


LOGO = cargar_logo()
LOGO_GRANDE = cargar_logo(300)


def fondo():
    """Fondo carbón con viñeta vino y rejilla de puntos sutil.

    Sin parámetros. Devuelve la imagen base RGB 1080×1920.
    """
    y = np.linspace(0, 1, ALTO)[:, None]
    x = np.linspace(0, 1, ANCHO)[None, :]
    r = np.sqrt((x - 0.5) ** 2 + (y - 0.42) ** 2)
    base = np.zeros((ALTO, ANCHO, 3), dtype=float)
    for i, c in enumerate(CARBON):
        base[:, :, i] = c
    vino = np.array(VINO, dtype=float)
    mezcla = np.clip((r - 0.35) * 0.55, 0, 0.38)[..., None]
    base = base * (1 - mezcla) + vino * mezcla
    img = Image.fromarray(base.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for gx in range(60, ANCHO, 60):
        for gy in range(60, ALTO, 60):
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(255, 255, 255, 14))
    return img


FONDO = fondo()


def cabecera(img, t):
    """Cabecera de marca: logo, REOX LAB y pastilla de crédito.

    Parámetros: imagen y tiempo en s. Sin retorno (dibuja encima).
    """
    img.paste(LOGO, (48, 36), LOGO)
    d = ImageDraw.Draw(img, "RGBA")
    texto(d, (188, 62), "REOX LAB", 46, BLANCO, "ExtraBold", "la")
    texto(d, (190, 116), "ciencia y tecnología sin humo", 25, GRIS, "Medium", "la")
    pastilla = "Simulado con Python / NumPy"
    w = ancho_texto(pastilla, 27, "SemiBold") + 44
    d.rounded_rectangle([ANCHO - 48 - w, 52, ANCHO - 48, 108], 28,
                        fill=(0, 0, 0, 110), outline=DORADO + (200,), width=2)
    texto(d, (ANCHO - 48 - w / 2, 64), pastilla, 27, DORADO, "SemiBold")


def pie(img, t, progreso=None):
    """Pie con barra de progreso por escenas y crédito de música.

    Parámetros: imagen, tiempo y fracción 0–1 opcional. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    frac = t / DURACION if progreso is None else progreso
    d.rounded_rectangle([80, 1812, 1000, 1824], 6, fill=(255, 255, 255, 36))
    d.rounded_rectangle([80, 1812, 80 + 920 * frac, 1824], 6, fill=DORADO + (255,))
    texto(d, (540, 1844), "Música generada con ACE-Step 1.5 (MIT)",
          24, GRIS, "Medium")


def a_px(puntos, caja=PANEL_XY, lim=LIM):
    """Convierte coordenadas del dominio (m) a píxeles del panel.

    Parámetros: puntos (N, 2) en metros, caja del panel y semilado.
    Devuelve arreglo (N, 2) de píxeles.
    """
    x0, y0, x1, y1 = caja
    escala = min(x1 - x0, y1 - y0) / (2 * lim)
    px = (x0 + x1) / 2 + puntos[:, 0] * escala
    py = (y0 + y1) / 2 - puntos[:, 1] * escala
    return np.column_stack([px, py])


def panel_base(img, caja=PANEL_XY):
    """Dibuja el panel principal con borde dorado y ejes.

    Parámetros: imagen y caja del panel. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(caja, 36, fill=PANEL + (235,),
                        outline=DORADO + (170,), width=3)
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    d.line([caja[0] + 24, cy, caja[2] - 24, cy], fill=(255, 255, 255, 40), width=2)
    d.line([cx, caja[1] + 24, cx, caja[3] - 24], fill=(255, 255, 255, 40), width=2)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=DORADO + (255,))


def flecha(d, origen, vector, color, largo=44, ancho=5):
    """Dibuja una flecha neón con punta triangular.

    Parámetros: dibujo, origen px, vector px, color, largo máximo
    y grosor. Sin retorno.
    """
    origen = (float(origen[0]), float(origen[1]))
    norma = math.hypot(vector[0], vector[1])
    if norma < 1e-6:
        return
    ux, uy = vector[0] / norma, vector[1] / norma
    fin = (origen[0] + ux * largo, origen[1] + uy * largo)
    d.line([origen, fin], fill=color + (215,), width=ancho)
    punta = 15
    for s in (1, -1):
        ang = math.atan2(uy, ux) + s * 2.65
        d.line([fin, (fin[0] + punta * math.cos(ang),
                      fin[1] + punta * math.sin(ang))],
               fill=color + (215,), width=ancho)


def campo_flechas(img, nombre, caja=PANEL_XY, lim=LIM, n=9, alfa=1.0):
    """Rejilla de flechas del campo dentro del panel.

    Parámetros: imagen, campo, caja, semilado, flechas por lado y
    factor de presencia. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    color = COLORES[nombre]
    eje = np.linspace(-lim * 0.82, lim * 0.82, n)
    for gx in eje:
        for gy in eje:
            u, v = modelo.campo(nombre, gx, gy)
            mag = math.hypot(float(u), float(v))
            if mag < 0.08:
                continue
            origen = a_px(np.array([[gx, gy]]), caja, lim)[0]
            factor = min(caja[2] - caja[0], caja[3] - caja[1]) / 920
            largo = (20 + 34 * min(mag / 2.4, 1.0)) * factor
            flecha(d, origen, (float(u), -float(v)), color,
                   largo=largo * alfa, ancho=4)


def posiciones(nombre, t):
    """Posiciones analíticas de las trazadoras en el tiempo t.

    Parámetros: campo y tiempo de escena en s. Devuelve (N, 2) en
    metros; cada trazadora renace según su fase (ciclo continuo).
    """
    ciclo = 2.6
    edad = ((t / ciclo + FASES) % 1.0) * ciclo
    if nombre == "fuente":
        return SEM_FUENTE * np.exp(0.62 * edad)[:, None]
    if nombre == "sumidero":
        return SEM_SUMIDERO * np.exp(-0.62 * edad)[:, None]
    ang = 0.85 * edad
    cos, sin = np.cos(ang), np.sin(ang)
    x = SEM_CIRC[:, 0] * cos - SEM_CIRC[:, 1] * sin
    y = SEM_CIRC[:, 0] * sin + SEM_CIRC[:, 1] * cos
    return np.column_stack([x, y])


def trazadoras(img, nombre, t, caja=PANEL_XY, lim=LIM):
    """Partículas con estela luminosa moviéndose en el campo.

    Parámetros: imagen, campo, tiempo de escena, caja y semilado.
    Sin retorno; recorta al panel con una máscara redondeada.
    """
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    color = COLORES[nombre]
    actual = posiciones(nombre, t)
    for paso, alfa in ((0.30, 46), (0.20, 80), (0.10, 130)):
        previas = posiciones(nombre, t - paso)
        pa = a_px(actual, caja, lim)
        pp = a_px(previas, caja, lim)
        for i in range(len(actual)):
            if np.hypot(*(actual[i] - previas[i])) > 1.2:
                continue  # renació: sin estela que cruce el panel
            d.line([tuple(pp[i]), tuple(pa[i])], fill=color + (alfa,), width=4)
    pa = a_px(actual, caja, lim)
    for i in range(len(actual)):
        x, y = pa[i]
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=color + (70,))
        d.ellipse([x - 4.5, y - 4.5, x + 4.5, y + 4.5], fill=(255, 255, 255, 235))
    mascara = Image.new("L", (ANCHO, ALTO), 0)
    ImageDraw.Draw(mascara).rounded_rectangle(caja, 36, fill=255)
    img.paste(Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB"),
              (0, 0), mascara)


def parcela_viva(img, nombre, t, caja=PANEL_XY, lim=LIM):
    """Parcela dorada deformándose en vivo con su área medida.

    Parámetros: imagen, campo, tiempo de escena, caja y semilado.
    Devuelve el área instantánea en m² (lazada sobre las esquinas).
    """
    ciclo = 3.4
    fase = (t % ciclo) / ciclo
    tau = fase * 0.5  # segundos de modelo, como en modelo.parcela
    a = 0.4
    esquinas = np.array([[-a, -a], [a, -a], [a, a], [-a, a]], dtype=float)
    if nombre == "fuente":
        finales = esquinas * math.exp(tau)
    elif nombre == "sumidero":
        finales = esquinas * math.exp(-tau)
    else:
        ang = tau * 2.2
        rot = np.array([[math.cos(ang), -math.sin(ang)],
                        [math.sin(ang), math.cos(ang)]])
        finales = esquinas @ rot.T
    area = modelo.area_poligono(finales)
    px = a_px(finales, caja, lim)
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.polygon([tuple(p) for p in px], fill=DORADO + (52,),
              outline=DORADO + (255,), width=6)
    for p in px:
        d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8],
                  fill=DORADO + (255,))
    mascara = Image.new("L", (ANCHO, ALTO), 0)
    ImageDraw.Draw(mascara).rounded_rectangle(caja, 36, fill=255)
    img.paste(Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB"),
              (0, 0), mascara)
    return area


def medidor(img, valor, color, y=1408):
    """Medidor de divergencia en vivo de −2 a +2 1/s con aguja.

    Parámetros: imagen, valor en 1/s, color y ordenada. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    x0, x1 = 150, 930
    d.rounded_rectangle([x0, y, x1, y + 34], 17, fill=(255, 255, 255, 34))
    centro = (x0 + x1) / 2
    pos = centro + (valor / 2.4) * (x1 - x0) / 2
    lo, hi = min(centro, pos), max(centro, pos)
    if hi - lo > 8:
        d.rounded_rectangle([lo, y, hi, y + 34], 17, fill=color + (230,))
    d.line([centro, y - 12, centro, y + 46], fill=BLANCO + (220,), width=4)
    d.ellipse([pos - 24, y - 7, pos + 24, y + 41], fill=BLANCO + (255,),
              outline=color + (255,), width=6)
    texto(d, (x0, y + 58), "−2", 30, GRIS, "SemiBold")
    texto(d, (centro, y + 58), "0", 30, GRIS, "SemiBold")
    texto(d, (x1, y + 58), "+2", 30, GRIS, "SemiBold")
    texto(d, (centro, y + 102), "divergencia div F (1/s)", 30, GRIS, "Medium")


def titulo_escena(img, titulo, frase, color=DORADO):
    """Título y frase de la escena sobre el panel.

    Parámetros: imagen, título, frase y color del título. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    texto(d, (540, 196), titulo, 72, color, "ExtraBold")
    texto(d, (540, 288), frase, 40, BLANCO, "SemiBold")


def cifra_grande(img, cadena, color, y=1512, tam=96):
    """Cifra estrella de la escena, grande y centrada.

    Parámetros: imagen, texto ya formateado, color y ordenada.
    Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    texto(d, (540, y), cadena, tam, color, "ExtraBold")


def escena_campo(img, nombre, t, titulo, frase, cifra):
    """Escena completa de un campo: flechas, trazadoras y parcela.

    Parámetros: imagen, campo, tiempo de escena, título, frase y
    texto de la cifra estrella. Devuelve el área de la parcela.
    """
    titulo_escena(img, titulo, frase, COLORES[nombre])
    panel_base(img)
    campo_flechas(img, nombre)
    trazadoras(img, nombre, t)
    area = parcela_viva(img, nombre, t)
    d = ImageDraw.Draw(img, "RGBA")
    texto(d, (540, 1330), FORMULAS[nombre], 44, GRIS, "SemiBold")
    valor = RES[nombre]["divergencia"]["media"]
    # Aguja que entra suave desde cero al abrir la escena.
    entrada = min(t / 0.9, 1.0)
    entrada = 1 - (1 - entrada) ** 3
    medidor(img, valor * entrada, COLORES[nombre])
    cifra_grande(img, cifra, COLORES[nombre], y=1628)
    return area


def escena_gancho(img, t):
    """Gancho 0–3 s: tres campos a la vez y bucle abierto.

    Parámetros: imagen y tiempo en s. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    texto(d, (540, 196), "La divergencia", 92, BLANCO, "ExtraBold")
    texto(d, (540, 308), "¿sale, entra… o gira sin cambiar?", 44, DORADO, "Bold")
    nombres = ["fuente", "sumidero", "circulacion"]
    for i, nombre in enumerate(nombres):
        x0 = 64 + i * 328
        caja = (x0, 430, x0 + 296, 920)
        panel_base(img, caja)
        campo_flechas(img, nombre, caja=caja, lim=2.2, n=6)
        trazadoras(img, nombre, t, caja=caja)
        d = ImageDraw.Draw(img, "RGBA")
        texto(d, (x0 + 148, 952), ETIQUETAS[nombre], 34,
              COLORES[nombre], "ExtraBold")
        valor = RES[nombre]["divergencia"]["media"]
        texto(d, (x0 + 148, 1008), coma(valor, signo=True), 60,
              COLORES[nombre], "ExtraBold")
    d = ImageDraw.Draw(img, "RGBA")
    pulso = 0.75 + 0.25 * math.sin(t * 4)
    texto(d, (540, 1180), "el giro esconde un cero…", 58,
          tuple(int(c * pulso) for c in DORADO), "ExtraBold")
    texto(d, (540, 1290), "un solo número lo decide: div F", 44, BLANCO, "SemiBold")
    texto(d, (540, 1420), "positivo expande · negativo comprime · cero conserva", 34, GRIS, "Medium")
    texto(d, (540, 1560), "medido, no dibujado", 38, DORADO, "SemiBold")


def escena_cajita(img, t):
    """Qué mide: flujo neto a través de una cajita de 1,00 m.

    Parámetros: imagen y tiempo de escena en s. Sin retorno.
    """
    titulo_escena(img, "¿Qué mide?", "flujo neto que sale por unidad de área",
                  CIAN)
    panel_base(img)
    campo_flechas(img, "fuente")
    trazadoras(img, "fuente", t)
    # Cajita de 1,00 m de lado centrada en el origen.
    esquinas = np.array([[-0.5, -0.5], [0.5, 0.5]])
    px = a_px(esquinas)
    d = ImageDraw.Draw(img, "RGBA")
    caja = (px[0][0], px[1][1], px[1][0], px[0][1])
    d.rounded_rectangle(caja, 14, fill=DORADO + (40,),
                        outline=DORADO + (255,), width=7)
    # Flechas de flujo saliendo por los cuatro lados, pulsando.
    pulso = 78 + 16 * math.sin(t * 5)
    cx, cy = 540, (PANEL_XY[1] + PANEL_XY[3]) / 2
    medio = (caja[2] - caja[0]) / 2
    flecha(d, (cx + medio, cy), (1, 0), DORADO, largo=pulso, ancho=8)
    flecha(d, (cx - medio, cy), (-1, 0), DORADO, largo=pulso, ancho=8)
    flecha(d, (cx, cy - medio), (0, -1), DORADO, largo=pulso, ancho=8)
    flecha(d, (cx, cy + medio), (0, 1), DORADO, largo=pulso, ancho=8)
    texto(d, (540, 1330), "cajita de 1,00 m × 1,00 m", 42, GRIS, "SemiBold")
    flujo = RES["fuente"]["flujo_neto_m2_s"]
    cifra_grande(img, f"flujo neto = {coma(flujo, signo=True)} m²/s", CIAN, y=1428, tam=72)
    texto(d, (540, 1588), "sale más de lo que entra: hay fuente", 40,
          BLANCO, "SemiBold")
    texto(d, (540, 1668), "y eso, por unidad de área, es la divergencia",
          34, GRIS, "Medium")


CODIGO = [
    "def divergencia_fd(campo, x, y, h=1e-4):",
    "    dudx = (campo(x+h, y)[0] - campo(x-h, y)[0]) / (2*h)",
    "    dvdy = (campo(x, y+h)[1] - campo(x, y-h)[1]) / (2*h)",
    "    return dudx + dvdy   # div F en 1/s",
]


def tarjeta_codigo(img):
    """Fragmento breve de código real (20–24 s) en tarjeta legible.

    Parámetros: imagen. Sin retorno; va bajo el panel, sin taparlo.
    """
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([64, 1348, 1016, 1696], 28, fill=(12, 12, 16, 242),
                        outline=DORADO + (220,), width=3)
    for i, linea in enumerate(CODIGO):
        texto(d, (104, 1396 + i * 66), linea, 33, (190, 230, 200),
              "SemiBold", "la")
    texto(d, (540, 1716), "diferencias finitas centradas, en modelo.py",
          30, GRIS, "Medium")


def escena_teorema(img, t):
    """Teorema: flujo neto / área = divergencia, en los tres campos.

    Parámetros: imagen y tiempo de escena en s. Sin retorno.
    """
    titulo_escena(img, "El teorema", "flujo neto ÷ área = divergencia media",
                  DORADO)
    d = ImageDraw.Draw(img, "RGBA")
    nombres = ["fuente", "sumidero", "circulacion"]
    for i, nombre in enumerate(nombres):
        y0 = 440 + i * 330
        entrada = min(max((t - i * 0.45) / 0.6, 0.0), 1.0)
        d.rounded_rectangle([80, y0, 1000, y0 + 290], 32,
                            fill=PANEL + (235,),
                            outline=COLORES[nombre] + (200,), width=3)
        texto(d, (140, y0 + 44), ETIQUETAS[nombre], 44,
              COLORES[nombre], "ExtraBold", "la")
        flujo = RES[nombre]["flujo_neto_m2_s"] * entrada
        div = RES[nombre]["flujo_entre_area_1_s"] * entrada
        texto(d, (540, y0 + 132),
              f"{coma(flujo, signo=True)} m²/s ÷ 1,00 m²", 52, BLANCO, "Bold")
        texto(d, (540, y0 + 204), f"= {coma(div, signo=True)} 1/s", 60,
              COLORES[nombre], "ExtraBold")
    texto(d, (540, 1480), "la cajita y las diferencias finitas coinciden",
          38, BLANCO, "SemiBold")
    texto(d, (540, 1560), "error máximo en rejilla: menor que 0,01 1/s",
          34, GRIS, "Medium")


def escena_veredicto(img, t):
    """Veredicto 36–42 s: tres tarjetas y la frase que se queda.

    Parámetros: imagen y tiempo de escena en s. Sin retorno.
    """
    titulo_escena(img, "Veredicto", "un número, tres destinos", DORADO)
    d = ImageDraw.Draw(img, "RGBA")
    filas = [
        ("fuente", "positivo: expande", "la parcela crece"),
        ("sumidero", "negativo: comprime", "la parcela mengua"),
        ("circulacion", "cero: conserva", "gira sin cambiar de área"),
    ]
    for i, (nombre, frase, detalle) in enumerate(filas):
        y0 = 440 + i * 330
        d.rounded_rectangle([80, y0, 1000, y0 + 290], 32,
                            fill=PANEL + (235,),
                            outline=COLORES[nombre] + (220,), width=4)
        valor = RES[nombre]["divergencia"]["media"]
        texto(d, (150, y0 + 66), coma(valor, signo=True), 84,
              COLORES[nombre], "ExtraBold", "la")
        texto(d, (150, y0 + 182), "1/s", 40, GRIS, "SemiBold", "la")
        texto(d, (960, y0 + 78), frase, 46, BLANCO, "ExtraBold", "ra")
        texto(d, (960, y0 + 152), detalle, 36, GRIS, "Medium", "ra")
        texto(d, (960, y0 + 212), ETIQUETAS[nombre], 32,
              COLORES[nombre], "Bold", "ra")
    texto(d, (540, 1488), "girar no es expandirse", 56, DORADO, "ExtraBold")
    texto(d, (540, 1584), "eso mide la divergencia", 40, BLANCO, "SemiBold")


def escena_final(img, t):
    """Tarjeta de suscripción, solo al final (42–45 s).

    Parámetros: imagen y tiempo de escena en s. Sin retorno.
    """
    d = ImageDraw.Draw(img, "RGBA")
    escala = 0.92 + 0.08 * min(t / 0.8, 1.0)
    tam = int(300 * escala)
    logo = LOGO_GRANDE.resize((tam, tam))
    img.paste(logo, (540 - tam // 2, 470), logo)
    d = ImageDraw.Draw(img, "RGBA")
    texto(d, (540, 880), "REOX LAB", 84, BLANCO, "ExtraBold")
    texto(d, (540, 1010), "Ciencia y tecnología sin humo", 52, DORADO, "Bold")
    texto(d, (540, 1128), "@reoxlab", 64, BLANCO, "ExtraBold")
    texto(d, (540, 1300), "suscríbete para más simulaciones medidas", 36,
          GRIS, "Medium")
    texto(d, (540, 1560), "Simulado con Python / NumPy", 30, GRIS, "Medium")
    texto(d, (540, 1616), "Música generada con ACE-Step 1.5 (MIT)", 30,
          GRIS, "Medium")


def fundido(img, alfa):
    """Aplica un fundido a negro parcial sobre la imagen.

    Parámetros: imagen y alfa 0–1 (1 = negro). Devuelve la imagen.
    """
    if alfa <= 0:
        return img
    negro = Image.new("RGB", (ANCHO, ALTO), CARBON)
    return Image.blend(img, negro, min(alfa, 1.0))


def fotograma(t):
    """Compone el fotograma completo en el tiempo t.

    Parámetros: t en segundos (0–45). Devuelve imagen RGB 1080×1920.
    """
    img = FONDO.copy()
    if t < 3.0:
        cabecera(img, t)
        escena_gancho(img, t)
    elif t < 10.0:
        cabecera(img, t)
        escena_cajita(img, t - 3.0)
    elif t < 17.0:
        cabecera(img, t)
        escena_campo(img, "fuente", t - 10.0, "Fuente",
                     "todo sale del centro: nace flujo",
                     f"{coma(RES['fuente']['divergencia']['media'], signo=True)} 1/s")
    elif t < 24.0:
        cabecera(img, t)
        if t < 20.0:
            escena_campo(img, "sumidero", t - 17.0, "Sumidero",
                         "todo entra al centro: muere flujo",
                         f"{coma(RES['sumidero']['divergencia']['media'], signo=True)} 1/s")
        else:
            titulo_escena(img, "Sumidero", "así se mide, línea a línea",
                          ROSA)
            panel_base(img)
            campo_flechas(img, "sumidero")
            trazadoras(img, "sumidero", t - 17.0)
            parcela_viva(img, "sumidero", t - 17.0)
            tarjeta_codigo(img)
    elif t < 33.0:
        cabecera(img, t)
        area = escena_campo(
            img, "circulacion", t - 24.0, "Circulación",
            "todo gira… y no se expande",
            f"{coma(RES['circulacion']['divergencia']['media'], signo=True)} 1/s")
        d = ImageDraw.Draw(img, "RGBA")
        texto(d, (540, 1740),
              f"área de la parcela: {coma(area)} m², constante",
              36, VERDE, "SemiBold")
    elif t < 36.0:
        cabecera(img, t)
        escena_teorema(img, t - 33.0)
    elif t < 42.0:
        cabecera(img, t)
        escena_veredicto(img, t - 36.0)
    else:
        escena_final(img, t - 42.0)
    if t < 42.0:
        pie(img, t)
    # Fundidos cortos en los cortes de escena.
    for corte in (3.0, 10.0, 17.0, 24.0, 33.0, 36.0, 42.0):
        if abs(t - corte) < 0.14:
            img = fundido(img, 0.55 * (1 - abs(t - corte) / 0.14))
    return img


def renderizar():
    """Renderiza el mp4, la portada t=30 s y el mosaico.

    Sin parámetros. Devuelve la ruta del vídeo generado.
    """
    if not MUSICA.exists():
        raise FileNotFoundError(f"falta la música: {MUSICA}")
    total = int(DURACION * FPS)
    comando = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
        "-i", str(MUSICA),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{DURACION:.3f}", "-movflags", "+faststart",
        str(SALIDA),
    ]
    proceso = subprocess.Popen(comando, stdin=subprocess.PIPE,
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
    for i in range(total):
        proceso.stdin.write(fotograma(i / FPS).tobytes())
    proceso.stdin.close()
    proceso.wait()
    if proceso.returncode != 0:
        raise RuntimeError("ffmpeg falló al renderizar")
    fotograma(30.0).save(PORTADA)
    # Mosaico de verificación: fotograma cada 2,5 s con etiqueta.
    tiempos = [0.5, 2.5, 5.0, 7.5, 10.5, 13.0, 15.5, 18.5, 21.5, 23.5,
               26.0, 30.0, 32.5, 34.5, 37.5, 40.5, 43.0, 44.5]
    mini = (270, 480)
    mosaico = Image.new("RGB", (mini[0] * 6, (mini[1] + 34) * 3), CARBON)
    d = ImageDraw.Draw(mosaico)
    for i, tt in enumerate(tiempos):
        x = (i % 6) * mini[0]
        y = (i // 6) * (mini[1] + 34)
        mosaico.paste(fotograma(tt).resize(mini), (x, y))
        d.text((x + 8, y + mini[1] + 4), f"t={coma(tt, 1)} s",
               font=fuente(24, "SemiBold"), fill=DORADO)
    mosaico.save(MOSAICO)
    (RAIZ / "resultados.json").write_text(
        json.dumps(RES, indent=2, ensure_ascii=False), encoding="utf-8")
    return SALIDA


if __name__ == "__main__":
    print(renderizar())
