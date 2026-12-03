# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-11-30 | decisión | Encargo rápido: en el cartel de diciembre cambiar la línea del 19/12 "KINTOS, ULLDECONA" → "QUIJOTE PUB, VINARÒS". |
| 2026-11-30 | instalación | Fuente Oswald (400/500/600) desde npm `@fontsource/oswald@5.0.17`, convertida a TTF con `fonttools` + `brotli` → `03_trabajo/fuentes/`. |
| 2026-11-30 | instalación | `opencv-python-headless` para borrar el texto antiguo (inpainting). |
| 2026-11-30 | versión | `cartel-diciembre_v03.png`: texto nuevo en Oswald 500 a la misma altura y anchura que las otras líneas, color y grano igualados. Script: `03_trabajo/editar_fecha_1912.py`. (v01/v02 eran pruebas de alineación descartadas.) |
| 2026-11-30 | instalación | Fuente Playfair Display (700/900) desde npm `@fontsource/playfair-display@5.0.20` → `03_trabajo/fuentes/`. |
| 2026-11-30 | versión | `cartel-diciembre-teaser_v01.png`: v03 con desenfoque gaussiano (radio 16, fechas ilegibles) + "MAÑANA" (Playfair 900) y "FECHAS DE DICIEMBRE" (Oswald 500), grano por encima. Script: `03_trabajo/teaser_manana.py`. |
| 2026-11-30 | versión | `cartel-diciembre_v04.png`: sobre v03 se añade "12/12 LIBRE POR VACACIONES" entre el 05/12 y el 18/12. Texto original separado del fondo y recolocado; interlineado 60→54 px para que quepan 6 filas sin tapar la cara. Script: `03_trabajo/anadir_fecha_1212.py`. |
| 2026-11-30 | versión | `cartel-diciembre_v05.png`: igual que v04 pero la línea "12/12 LIBRE POR VACACIONES" en rojo (200, 22, 34), en sintonía con el rojo de los labios. Script: `03_trabajo/anadir_fecha_1212_rojo.py`. |
| 2026-11-30 | versión | `cartel-diciembre_v06.png`: como v05 (rojo) pero el texto queda solo "12/12 VACACIONES". Script: `03_trabajo/anadir_fecha_1212_vacaciones.py`. |
| 2026-11-30 | versión | `cartel-diciembre_v07.png`: v06 + "31/12 ¿DÓNDE ACABA EL AÑO?" (fecha por confirmar). 7 filas, interlineado 49 px. Script: `03_trabajo/anadir_fecha_3112.py` (el 2º argumento cambia el texto del 31/12). |
| 2026-11-30 | versión | `cartel-diciembre_v08.png`: el 31/12 pasa a llevar una barra negra de "censurado" (240 px) en lugar de texto. `python3 03_trabajo/anadir_fecha_3112.py <salida> BARRA`. |
| 2026-11-30 | versión | `cartel-diciembre_v09.png`: el 31/12 cambia la barra negra por "???????..........." (texto del usuario). `python3 03_trabajo/anadir_fecha_3112.py <salida> '???????...........'`. |
| 2026-11-30 | versión | `cartel-diciembre_v10.png`: el 31/12 pasa a "¿¿¿¿¿¿...........??????" (texto del usuario). |
| 2026-11-30 | versión | `cartel-diciembre_v11.png`: v10 + "23/12 @blendded.events" entre el 19/12 y el 24/12 (handle en minúsculas, tal cual). 8 filas, interlineado 45 px. Script: `03_trabajo/anadir_fecha_2312.py <salida> '¿¿¿¿¿¿...........??????'`. |
| 2026-12-01 | versión | `cartel-diciembre_v12.png`: el 23/12 pasa a "BLENDDED.EVENTS" (mayúsculas, sin @), como pidió el usuario. Script: `03_trabajo/anadir_fecha_2312.py`. |
| 2026-12-01 | versión | `cartel-diciembre_v13.png`: al lado de "BLENDDED.EVENTS" se añade "(@FRENESÍ/CLUB)" más pequeño (60 %), alineado a la línea base, para no desbordar la columna. Script: `03_trabajo/anadir_fecha_2312.py`. |
| 2026-12-01 | versión | `cartel-diciembre_v14.png`: el paréntesis del 23/12 pasa a "(@FRENESI_CLUB)", el usuario real de Instagram. |
| 2026-12-01 | versión | `cartel-diciembre_v15.png`: nuevo diseño de la lista en 3 columnas (día a 60 px del borde izquierdo, sitio centrado, ciudad a 60 px del borde derecho, sin comas). Todas las filas re-renderizadas en Oswald sobre el original limpio. Se añade VINARÒS al 23/12 (Frenesí está en Vinaròs, pendiente de confirmar con el usuario). Script: `03_trabajo/fechas_columnas.py`. |
| 2026-12-01 | versión | `cartel-diciembre_v16.png`: se quita "(@FRENESI_CLUB)" del 23/12; queda "23/12 BLENDDED.EVENTS VINARÒS". Script: `03_trabajo/fechas_columnas.py`. |
| 2026-12-03 | decisión | El usuario vuelve al diseño de una columna (manda v12 tal cual); se descarta el de 3 columnas (v15/v16). |
| 2026-12-03 | versión | `cartel-diciembre_v17.png`: base v12 + "04/12 QUIJOTE PUB, VINARÒS" arriba del todo. 9 filas: lista al 92 %, empieza en y=252, interlineado 42 px (con 41 px a tamaño completo se pisaban los acentos). Script: `03_trabajo/anadir_fecha_0412.py <salida> '¿¿¿¿¿¿...........??????'`. |
