# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-05 | decisión | Proyecto creado. Fase IDEA. Referencia guardada en 01_referencias/visual/. Borrador de BRIEF con preguntas abiertas. |
| 2026-12-05 | decisión | Logo recibido (02_assets/entrada/logo-blendded.jpg). Formato: solo post 4:5. Datos de la fiesta del semáforo (Frenesí, Vinaròs, 23/12) añadidos al brief. |
| 2026-12-05 | decisión | Brief aprobado. Sin slogan. Hora 00:00h. 23/12/2026 = miércoles. |
| 2026-12-05 | instalación | Fuentes @fontsource (npm) 5.3.0: Gloock (logo), Bodoni Moda italic (temática/semáforo), Inter Tight (datos). Licencia OFL. Copiadas a 03_trabajo/fuentes/. |
| 2026-12-05 | instalación | Playwright + Chromium (preinstalados) para exportar PNG. Python PIL 13 + numpy 2.5 para la foto de prueba. |
| 2026-12-05 | decisión | Sin acceso a bancos de fotos desde el contenedor: foto de prueba sintética generada (02_assets/generados/foto-prueba-club_v01.jpg). |
| 2026-12-05 | versión | v01: plantilla-blendded_v01.html (un solo archivo, offline) + cartel-semaforo-frenesi_v01.png. |
| 2026-12-05 | decisión | Usuario aporta foto de semáforo (captura de visor: 02_assets/entrada/foto-semaforo_captura.jpg). Botones del visor eliminados con inpainting → 02_assets/generados/foto-semaforo-limpia_v01.jpg. |
| 2026-12-05 | instalación | opencv-python-headless (pip) para limpiar la captura (script 03_trabajo/scripts/limpiar-captura.py). |
| 2026-12-05 | versión | v02: control "Conservar luces de color" (las luces rojas/verdes no se tiñen de morado y brillan), zoom hasta 0.5 con relleno desenfocado, franja del semáforo en cristal esmerilado. Ejemplo con zoom 1.08 · horiz 0.42 · vert 0.15. |
| 2026-12-05 | versión | v03: sin leyenda del semáforo (queda como opción desactivada en la plantilla). Ajuste de "conservar luces" para que la luz verde recupere color. Ejemplo con zoom 1 · horiz 0.45 · vert 0.5. |
| 2026-12-05 | decisión | Feedback: "demasiado elegante, más urbano". Se mantiene el logotipo serif (marca) y se cambia todo lo demás a estilo calle. |
| 2026-12-05 | instalación | Fuentes @fontsource 5.3.0: Anton (condensada gruesa) y Permanent Marker (rotulador). Licencia OFL. |
| 2026-12-05 | versión | v04: estilo urbano (por defecto) — foto en B/N contrastada con duotono morado, grano de fotocopia, cinta superior con texto, temática a rotulador amarillo, pegatinas rojo/amarillo/verde, fecha gigante en Anton gastada, etiquetas tipo pegatina. El estilo elegante sigue disponible en un selector. |
| 2026-12-05 | decisión | Usuario aporta logo oficial cromado en PNG transparente (02_assets/entrada/logo-blendded-cromado.png). Sustituye a la recreación tipográfica en ambos estilos. Copia recortada a 1400px en 03_trabajo/logo-blendded_1400.png, incrustada en la plantilla. |
| 2026-12-05 | versión | v05: estilo urbano con el logo oficial; temática y pegatinas bajadas para no pisar el destello inferior del logo. |
| 2026-12-05 | versión | v06: temática "Semáforo" (antes "Fiesta del semáforo"), rotulador más grande y bajado para no tocar el destello del logo. |
| 2026-12-05 | versión | v07: entradas en blendded.es (antes Forvenues). La etiqueta de entradas se alinea a la derecha según el largo del texto. |
| 2026-12-05 | versión | v08: quitado el efecto de desgaste de la fecha (dejaba puntitos blancos/transparentes alrededor). |
| 2026-12-05 | versión | v09: quitada la palabra "DJS" en amarillo; los nombres de los DJs empiezan en el margen izquierdo. |
| 2026-12-05 | versión | v10: toque "cartel impreso" inspirado en la referencia — "SEMÁFORO" en bloque gigante (Anton) a todo el ancho y fecha en el mismo color lila plano (#e4ccff) con textura de tinta/serigrafía (aplicada en capa aparte, sin agujerear el fondo). Pegatinas movidas a la derecha bajo el título. |
| 2026-12-05 | versión | v11: logo recto (sin giro) y "SEMÁFORO" más pequeño (~72% del ancho), algo más arriba; pegatinas subidas en proporción. |
| 2026-12-05 | versión | v12: "SEMÁFORO" y fecha en el morado de los destellos del logo (#a015fa, muestreado del PNG oficial). |
| 2026-12-05 | decisión | Morado del logo descartado: se vuelve al lila claro. La versión vigente es la v11 (fuente revertida, idéntica a plantilla-blendded_v11.html). |
| 2026-12-05 | versión | v13: sin la cinta superior (queda como opción desactivada). Logo subido al hueco de la cinta y "SEMÁFORO" más arriba; pegatinas acompañan. |
| 2026-12-05 | versión | FINAL aprobado por el usuario: v13 → 04_salidas/final/cartel-semaforo-frenesi_final.png y plantilla-blendded_final.html. |
| 2026-12-05 | versión | Plantilla v14: selector de formato post 4:5 / story 9:16 (1080×1920). En story, el bloque de arriba baja 250 px y el de abajo 290 px para respetar las zonas que tapa Instagram. El post sale idéntico a la v13 (comprobado píxel a píxel). |
| 2026-12-05 | versión | Story v01 (cartel-semaforo-frenesi-story_v01.png): foto con zoom 1 · horiz 0.70 · vert 0.5 para centrar la luz roja. Probado zoom 0.78 con relleno desenfocado: se notaban los bordes de la foto, descartado. |
| 2026-12-06 | decisión | Temática cambia de "Semáforo" a "Traffic Light Party". |
| 2026-12-06 | versión | Plantilla v15: la temática se parte en dos líneas con "/" (o sola si es larga); cada línea se ajusta al ancho del bloque y las pegatinas se colocan debajo. Story v02 (cartel-traffic-light-party-story_v02.png) y, de regalo, post con el mismo texto (cartel-traffic-light-party_v01.png, sin aprobar). |
