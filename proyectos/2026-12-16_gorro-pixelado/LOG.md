# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-16 | instalación | opencv-python-headless 5.1.0 (pip) — seguimiento del gorro por color frame a frame |
| 2026-12-16 | decisión | Se pixela la forma del gorro (máscara del rojo, dilatada y en rejilla de bloques de 12 px), no un rectángulo, y se corta en el borde del gorro sobre la frente para no tapar los ojos |
| 2026-12-16 | versión | v01 → `04_salidas/borradores/gorro-pixelado_v01.mp4` (script `03_trabajo/pixelar_gorro.py`) |
| 2026-12-16 | feedback | Usuario: "la cara no se la pixeles" |
| 2026-12-16 | decisión | El corte inferior pasa a ser exacto al píxel en el borde del gorro (+3 px), sin redondear a bloques; revisados los 445 frames: cara limpia y logo tapado en todos |
| 2026-12-16 | versión | v02 → `04_salidas/borradores/gorro-pixelado_v02.mp4` |
| 2026-12-16 | feedback | Usuario: "le has bajado la calidad al video" |
| 2026-12-16 | decisión | Nuevo script `03_trabajo/pixelar_gorro_yuv.py`: se trabaja en YUV 4:2:0 (sin conversión a RGB, el resto del fotograma no se toca), etiquetas de color BT.709 como el original, x264 CRF 12 preset slower, audio copiado tal cual |
| 2026-12-16 | versión | v03 → `04_salidas/borradores/gorro-pixelado_v03.mp4`. Fidelidad fuera del gorro (PSNR luma): v02 42,9 dB → v03 48,0 dB |
| 2026-12-16 | feedback | Usuario: "¿con la misma calidad del mío lo podrías hacer?" |
| 2026-12-16 | versión | v04 → `04_salidas/borradores/gorro-pixelado_v04.mp4`, mismo script con CRF 1 (H.264 High 4:2:0, reproducible en iPhone). Fuera del gorro: PSNR 55,3 dB y 99,5 % de píxeles idénticos (±1) al original. 21 MB |
