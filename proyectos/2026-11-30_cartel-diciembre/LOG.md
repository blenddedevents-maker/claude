# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-11-30 | decisión | Encargo rápido: en el cartel de diciembre cambiar la línea del 19/12 "KINTOS, ULLDECONA" → "QUIJOTE PUB, VINARÒS". |
| 2026-11-30 | instalación | Fuente Oswald (400/500/600) desde npm `@fontsource/oswald@5.0.17`, convertida a TTF con `fonttools` + `brotli` → `03_trabajo/fuentes/`. |
| 2026-11-30 | instalación | `opencv-python-headless` para borrar el texto antiguo (inpainting). |
| 2026-11-30 | versión | `cartel-diciembre_v03.png`: texto nuevo en Oswald 500 a la misma altura y anchura que las otras líneas, color y grano igualados. Script: `03_trabajo/editar_fecha_1912.py`. (v01/v02 eran pruebas de alineación descartadas.) |
| 2026-11-30 | instalación | Fuente Playfair Display (700/900) desde npm `@fontsource/playfair-display@5.0.20` → `03_trabajo/fuentes/`. |
| 2026-11-30 | versión | `cartel-diciembre-teaser_v01.png`: v03 con desenfoque gaussiano (radio 16, fechas ilegibles) + "MAÑANA" (Playfair 900) y "FECHAS DE DICIEMBRE" (Oswald 500), grano por encima. Script: `03_trabajo/teaser_manana.py`. |
