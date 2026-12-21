# divergencia — SPEC v1.1.0

Vídeo Reox Lab 9:16, 45,0 s exactos, 1080×1920, 30 fps. Publicación prevista: viernes 25 de junio de 2027, 19:00 CST (tras 13-modelos-ml, jue 24 jun; hueco verificado libre en la tabla maestra el 2026-12-20). Textos en borrador, sin crons ni redes hasta aprobación de textos y visto bueno final de Francisco; FB/YT/X tocarían el 28 may 2027 (28 días antes) tras aprobar.

## Idea
Intuición geométrica de la divergencia ∇·F en campos vectoriales 2D: positiva = fuente que se expande, negativa = sumidero que comprime, cero = circulación sin expansión ni compresión. Gancho con bucle abierto («el giro esconde un cero») que el contraste de la circulación cumple.

## Datos y medición (propios, Python/NumPy en Magi)
- Tres campos: fuente F=(x, y), sumidero F=(−x, −y), circulación F=(−y, x). Coordenadas en m, velocidad en m/s, divergencia en 1/s.
- Divergencia por diferencias finitas centradas en rejilla 41×41: fuente +2,00 1/s, sumidero −2,00 1/s, circulación 0,00 1/s (error máximo ~2×10⁻¹² 1/s).
- Flujo neto ∮F·n dl en cajita de 1,00 m × 1,00 m: +2,00 / −2,00 / 0,00 m²/s; flujo÷área = divergencia (teorema verificado numéricamente).
- Parcela cuadrada de 0,80 m (0,64 m²) advectada con RK4 durante 0,50 s: fuente 1,74 m² (×e), sumidero 0,24 m² (÷e), circulación 0,64 m² constante.
- Partículas trazadoras en vivo con estela, flechas del campo, parcela dorada deformándose con área medida, medidor de divergencia −2…+2.

## Formato y marca
- Guion: gancho 0–3 s; cajita de flujo 3–10 s; fuente 10–17 s; sumidero 17–20 s; código breve 20–24 s; circulación 24–33 s; teorema 33–36 s; veredicto 36–42 s; tarjeta de suscripción solo al final 42–45 s («Ciencia y tecnología sin humo» + @reoxlab).
- Logo v2 circuito dorado en cabecera desde el fotograma 0; paleta vino #80001E, dorado #CCA757, carbón #131315; Montserrat; español, coma decimal, métrico; una cifra por plano; sin narración genérica.
- Sin leyenda de crédito ni fuente en vídeo ni textos (fuente solo en notas internas). Crédito en pantalla: «Simulado con Python / NumPy».
- Música: pista nueva generada con ACE-Step 1.5 (MIT) en Magi, techno épico cinematográfico instrumental 128 BPM, semilla 20270625, 45,000 s, normalizada a ≈−14 LUFS, pico ≤−1 dBTP. Sin crédito ACE-Step en pantalla ni textos (regla de Francisco 2026-12-21).
- Toda función comentada en español (qué hace, parámetros, qué devuelve). Repos: GitHub público reoxlab/divergencia y Gitea privado fpena/divergencia, rama dev por defecto, push solo a dev. Graphify local en Magi.
