# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-16 | instalación | opencv-python-headless 5.1.0 (pip) — seguimiento del gorro por color frame a frame |
| 2026-12-16 | decisión | Se pixela la forma del gorro (máscara del rojo, dilatada y en rejilla de bloques de 12 px), no un rectángulo, y se corta en el borde del gorro sobre la frente para no tapar los ojos |
| 2026-12-16 | versión | v01 → `04_salidas/borradores/gorro-pixelado_v01.mp4` (script `03_trabajo/pixelar_gorro.py`) |
| 2026-12-16 | feedback | Usuario: "la cara no se la pixeles" |
| 2026-12-16 | decisión | El corte inferior pasa a ser exacto al píxel en el borde del gorro (+3 px), sin redondear a bloques; revisados los 445 frames: cara limpia y logo tapado en todos |
| 2026-12-16 | versión | v02 → `04_salidas/borradores/gorro-pixelado_v02.mp4` |
