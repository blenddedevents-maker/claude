# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| | decisión / instalación / versión | |

## 2026-12-07 — Vídeo más nítido
- Entrada: `02_assets/entrada/original.mov` (720x1280, 30 fps, 1,4 s, sin audio, se ve pixelado por la compresión).
- Instalado: torch 2.15 (CPU) + spandrel 0.4.2 (pip), para usar modelos Real-ESRGAN.
- Modelos probados: RealESRGAN_x4plus (180 s/fotograma, piel demasiado lisa) → descartado; realesr-general-x4v3 (unos 11 s/fotograma, más natural) → elegido.
- Proceso: `03_trabajo/upscale.py` (x4 con IA → Lanczos a 1080x1920) + unsharp suave + H.264 CRF 16.
- Salida: `04_salidas/borradores/video-nitido_v01.mp4` (+ `comparacion_v01.png`: original a la izquierda, mejorado a la derecha).
