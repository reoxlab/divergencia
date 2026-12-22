# divergencia — Reox Lab v1.1.0

Vídeo 9:16 de 45,0 s (1080×1920, 30 fps): la intuición geométrica de la divergencia en campos vectoriales 2D, medida con Python/NumPy propio.

## Cifras medidas
- Fuente F=(x, y): divergencia **+2,00 1/s** (diferencias finitas centradas en rejilla 41×41).
- Sumidero F=(−x, −y): divergencia **−2,00 1/s**.
- Circulación F=(−y, x): divergencia **0,00 1/s** aunque todo gira.
- Flujo neto en cajita de 1,00 m × 1,00 m: +2,00 / −2,00 / 0,00 m²/s; flujo÷área = divergencia (teorema verificado numéricamente).
- Parcela de 0,64 m² advectada con RK4 durante 0,50 s: 1,74 m² en la fuente, 0,24 m² en el sumidero, 0,64 m² constante en la circulación.

## Cómo correr
```bash
python3 modelo.py            # imprime las cifras medidas en JSON
python3 -m pytest tests -q   # 6 pruebas
python3 render.py            # genera mp4, portada y mosaico (requiere assets/divergencia-ace-step-45s.wav)
```

## Créditos
Simulado con Python / NumPy. Música instrumental generada localmente, pista propia de 45,000 s a 128 BPM, normalizada a ≈−14 LUFS.
