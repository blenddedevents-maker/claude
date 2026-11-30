# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-11-30 | decisión | Filtro "flash directo + película retro" sobre foto de estudio, usando la foto del camping como referencia. |
| 2026-11-30 | instalación | Ninguna nueva: Python 3 + Pillow 13.0.0 + NumPy 2.5.3 (ya instalados). |
| 2026-11-30 | versión | v01: caída de luz de flash (centro quemado, bordes oscuros), contraste duro, sombras frías/verdosas, altas cálidas, negros lavados, grano y leve desenfoque. Script: `03_trabajo/filtro_flash_retro.py`. |
| 2026-11-30 | instalación | SciPy 1.18.1 (pip) para suavizados del relleno vertical. |
| 2026-11-30 | decisión | Vertical 4:5 (1620x2025): se rellena arriba (pared) y abajo (el cubo se alarga como peana). No se recorta al sujeto. |
| 2026-11-30 | versión | v02: relleno vertical + filtro flash (centro 0.45/0.52) + efecto cámara desechable: aberración cromática, esquinas blandas, viñeta, fuga de luz naranja a la derecha, fecha naranja '98 11 30. Scripts: `extender_vertical.py`, `camara_retro.py`. |
| 2026-11-30 | versión | v03: se borra la línea diagonal del fondo (unión pared/suelo) a la derecha de la pierna; el fondo queda liso y claro. Script: `quitar_linea_fondo.py`. |
| 2026-11-30 | versión | v04: quitada la mancha gris junto al vaquero (`limpiar_mancha_pierna.py`); formato historia Instagram 9:16 (recorte lateral 110:1470 + relleno arriba/abajo, exportado también a 1080x1920); fuga de luz y fecha en rojo en vez de naranja. |
| 2026-11-30 | versión | v05: la parte de abajo pasa a ser agua de lago con el reflejo invertido (línea de agua y=1610), ondas, desenfoque y tono frío. Ondas demasiado dentadas. Script: `reflejo_lago.py`. |
| 2026-11-30 | versión | v06: ondas más suaves y anchas, más desenfoque vertical, bandas de luz del agua. Exportada también a 1080x1920. |
