# LOG — cartel Bad Santa (Traffic Light Party)

## 2026-12-07
- Encargo: poner "BAD SANTA" en el cartel original como en el de ejemplo, añadir al oso el mismo gorro de Navidad (sin tocarle los ojos) y añadir puntitos blancos medio opacos a modo de copos de nieve.
- Instalaciones: opencv-python-headless (pip; recorte del gorro con GrabCut, inpainting), fonts-montserrat (apt; tipografía Montserrat Black para "BAD SANTA").
- `03_trabajo/extraer_gorro.py` → `02_assets/generados/gorro-navidad.png` (gorro recortado del ejemplo).
- `03_trabajo/componer_cartel.py`: fondo reconstruido, logo/título/etiquetas reducidos para dejar sitio a "BAD SANTA", texto quitado de la pantalla, escena al 92 %, gorro alineado con los ojos (que no se tocan), copos.
- v01: faltaba el bloque inferior (fecha/DJs) y los copos difuminados tenían halo → corregido en v02.
- v02: borrador para revisar.
