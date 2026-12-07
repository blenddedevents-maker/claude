# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-07 | decisión | Proyecto creado desde plantilla. Brief en borrador a partir del encargo del usuario. |
| 2026-12-07 | decisión | Verificado: 23/12/2026 cae en miércoles. Señalada posible ambigüedad de "00:00H". |
| 2026-12-07 | bloqueo | Falta logotipo original y referencias: no se arranca ejecución sin ellos. |
| 2026-12-07 | material | Logos BLENDDED y FRENESÍ recibidos (PNG/WebP con transparencia) → 02_assets/entrada/ |
| 2026-12-07 | instalación | bpy 5.3.0 (Blender como módulo Python, Cycles CPU) — render fotorrealista del semáforo |
| 2026-12-07 | instalación | scipy 1.18.1 — revelado (halo, grano, aberración) |
| 2026-12-07 | instalación | fonttools + brotli — inspección de fuentes |
| 2026-12-07 | instalación | @fontsource-variable/archivo (npm, licencia OFL) — tipografía |
| 2026-12-07 | herramienta | Playwright/Chromium preinstalado — exportación HTML→PNG a píxel exacto |
| 2026-12-07 | versión | v01 (borrador interno, sin Navidad). Correcciones: viseras, matriz LED, emisión |
| 2026-12-07 | decisión | Usuario pide toque navideño → guirnaldas reales en calle + microluces en poste |
| 2026-12-07 | versión | v02: render con alumbrado navideño (160 spp, 1080×1350) + revelado + maqueta. Exportado 1x y @2x |
| 2026-12-07 | decisión | Ronda final de DA (sin rediseño): título 196→174 px; fecha 23/12 a 184 px fina + estrella BLENDDED; line up en filas con filetes; base con más aire (sin filete, margen 78 px) |
| 2026-12-07 | decisión | Detalle de marca: chispa de 4 puntas del logotipo redibujada plana en plata (#c3c8cf), junto a la fecha y como separador FRENESÍ ✦ VINARÒS. El logotipo no se toca |
| 2026-12-07 | decisión | Navidad: se añade capa de copos (52, render aparte con misma cámara/luz). Rama de abeto en primer plano PROBADA Y DESCARTADA: a f/1.4 se lee como mancha gris, no como abeto |
| 2026-12-07 | decisión | Revelado: rojo de la lente más intenso (solo tonos rojos) |
| 2026-12-07 | versión | v03 exportada 1080×1350 y @2x. Pendiente de aprobación para pasar a final/ |
| 2026-12-07 | decisión | Refinamiento navideño v04 (capa aparte, misma cámara; semáforo/fondo como holdout para oclusión real): microluces oro y plata a 5-7 m (bokeh pequeño) arriba dcha. y cortina en borde izq.; 150 copos pequeños (algunos teñidos por las lentes); rama de abeto en el plano de foco, esquina sup. dcha., con microluces |
| 2026-12-07 | decisión | Revelado: bombillas cálidas viradas a oro (solo luces cálidas poco saturadas; lentes y luces frías intactas) |
| 2026-12-07 | versión | v04 exportada 1080×1350 y @2x. Maqueta, textos y logo sin cambios respecto a v03. Pendiente de aprobación para final/ |
| 2026-12-07 | técnico | Corrección: la capa navideña se guardaba con alpha y las luces desenfocadas se recortaban (v04 se veía más tenue de lo previsto). Ahora la capa se renderiza sobre negro y se suma en modo trama (screen) |
| 2026-12-07 | decisión | v05: guirnalda muy desenfocada cerca del objetivo (discos ámbar grandes, franja sup. dcha.); destellos dorados sueltos cerca del foco; nieve sin cambios; rama de abeto retirada (ambigua) |
| 2026-12-07 | decisión | v05: antetítulo "CHRISTMAS EDITION" en dorado (#d9b67c) con la estrella BLENDDED, entre logo y título |
| 2026-12-07 | versión | v05 exportada 1080×1350 y @2x. Pendiente de aprobación para final/ |
| 2026-12-07 | material | Nuevas referencias: carteles reales de Frenesí (Tardeo Navidad, Rock Frenético) y cartel propio del usuario con el oso → 01_referencias/visual/ |
| 2026-12-07 | versión | v06: decoración navideña 3D (abeto con nieve y escarcha, bolas roja/dorada/plateada, microluces) en esquinas sobre la v05 |
| 2026-12-07 | decisión | v07 (no entregada): fusión sobre fondo nocturno con el oso re-iluminado; descartada al pedir el usuario que SU cartel sea la base |
| 2026-12-07 | aviso | El oso del usuario es el personaje "Ted" (Universal). Se avisó del riesgo de derechos; el usuario decide usarlo y asume la imagen |
| 2026-12-07 | instalación | rembg 2.0.89 (modelos BiRefNet / ISNet) — recorte del oso, semáforos y monitor del cartel del usuario |
| 2026-12-07 | decisión | v08: base = cartel del usuario (fondo lila, oso + 3 semáforos + monitor, etiquetas, 23.12). Del nuestro: título BAD SANTA + subtítulo TRAFFIC LIGHT PARTY (petición del usuario), tipografía Archivo, abeto 3D con nieve y bolas en esquinas superiores y laterales, nieve suave, estrella BLENDDED en la CTA; los 3 puntos de color pasan a ser 3 bolas (roja, dorada, verde) |
| 2026-12-07 | versión | v08 exportada 1080×1350 y @2x (cartel-bad-santa_v08). Fecha en formato 23.12 como en el cartel del usuario |

## v09 — sin decoración, copos y gorro al oso
- Feedback: v08 «demasiado cargado». Se quitan ramas de abeto y bolas (y las 3 bolas de abajo → vuelven las 3 luces de semáforo en CSS, como el cartel original).
- Gorro de Papá Noel 3D (`03_trabajo/gorro_navidad.py`, Blender/Cycles, vista Standard para que el rojo no se vuelva rosa) inclinado a la derecha, sin tapar la luz roja del semáforo superior → `02_assets/generados/gorro-navidad_render_v09.png`.
- Fondo: `fondo_v09.py` (lila + pieza central + gorro con sombra suave; sin nieve interna).
- Copos: `nieve_v09.py` → `copos-nieve_v09.png`, capa por encima del texto (pequeños nítidos, medianos y unos pocos grandes desenfocados) con sombra muy leve para que se lean sobre el lila.
- Salida: `04_salidas/borradores/cartel-bad-santa_v09.png` (+@2x).
- Exportado también en WEBP 1080×1350 (mismo formato que el cartel del usuario): cartel-bad-santa_v09.webp
