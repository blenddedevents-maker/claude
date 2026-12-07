# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-07 | decisión | Base: cartel del oso. Título SEMÁFORO → TRAFFIC LIGHT PARTY. Info (fecha, DJs, etiquetas, entradas, bolitas) con el estilo del cartel lila. Logo BLENDDED cromado recortado del cartel lila, en pequeño dentro de pastilla oscura. |
| 2026-12-07 | instalación | Fuentes Anton y Bebas Neue 5.3.1 (npm @fontsource, convertidas a TTF con fonttools) → `03_trabajo/fuentes/`. Pillow 13 ya instalado. |
| 2026-12-07 | versión | v01 → `04_salidas/borradores/cartel-oso-traffic-light_v01.png` (script `03_trabajo/componer_cartel.py`). |
| 2026-12-07 | versión | v02 → logo BLENDDED sin pastilla: solo letras cromadas + destellos + halo lila suave, algo más grande (430 px). |
| 2026-12-07 | instalación | scipy 1.18.1 (pip) → detectar el fondo conectado a los bordes para teñirlo. |
| 2026-12-07 | versión | v03 → fondo teñido de lila claro (#E8DCFA aprox.), oso, semáforos y monitor intactos. |
| 2026-12-07 | versión | v04 → título por colores de semáforo (TRAFFIC verde, LIGHT naranja, PARTY rojo) con sombra morada oscura; logo BLENDDED matizado (tinte lavanda, menos brillo/contraste, halo más suave). |
| 2026-12-07 | versión | v05 → "BAD SANTA" en la trasera del portátil, tamaño medio, rojo semáforo con sombra morada (estilo del título). |
| 2026-12-07 | versión | v06 → "BAD SANTA" en lila (mismo morado que el 23.12). |
| 2026-12-07 | decisión | Del ejemplo del usuario (`01_referencias/visual/ejemplo-bad-santa_referencia.jpg`) solo se toma "BAD SANTA": grande, Inter Display Black, morado muy oscuro, encima de TRAFFIC LIGHT PARTY. Nada más del ejemplo (ni ramas ni bolas). |
| 2026-12-07 | versión | v07 → BAD SANTA en cabecera (se quita del portátil), título TLP más pequeño, escena del oso reducida al 88 %, gorro de Papá Noel dibujado a mano con Pillow (`03_trabajo/gorro.py`), nieve: puntitos blancos redondos semiopacos. |
| 2026-12-07 | intento | Buscar foto libre de gorro (Wikimedia, Pixabay, Pexels, Unsplash): bloqueado por la red del entorno (403/429). |
| 2026-12-07 | versión | v08 → gorro realista (`03_trabajo/gorro_real.py`): terciopelo rojo y pelo blanco hechos con miles de hebras, volumen y luz como la foto, sombra de contacto sobre el oso, oreja izquierda por delante. Sustituye al gorro tipo pegatina de v07. |
| 2026-12-07 | decisión | El usuario aporta su propio cartel (`01_referencias/visual/ejemplo-gorro_referencia.jpg`, 832x1248) y lo quiere así. Única corrección pedida: "FRENÈSÍ" → "FRENESÍ" (se borra el acento grave de la primera E). |
| 2026-12-07 | versión | v09 → `cartel-bad-santa_v09.png` (tamaño original) + `cartel-bad-santa_v09_1080x1620.png` (ampliado con nitidez suave). |
| 2026-12-07 | versión | v10 → `cartel-bad-santa_v10_4x5.png` (1080x1350, 4:5): cartel v09 escalado a 1350 de alto, laterales rellenados con fondo lila limpio + nieve + copos del propio cartel (`03_trabajo/formato_4x5.py`); logo Frenesí del primer cartel recoloreado al morado oscuro, abajo a la derecha. |
| 2026-12-07 | versión | v11 → `cartel-bad-santa_v11_4x5.png`: logo Frenesí sustituido por el PNG amarillo del usuario (`02_assets/entrada/logo-frenesi_amarillo.png`) dentro de pastilla morada oscura. |
| 2026-12-07 | versión | v12 → `cartel-bad-santa_v12_4x5.png`: logo Frenesí sin pastilla, solo letras amarillas con contorno/sombra morada sutil, más grande (50 px alto), centrado abajo; el cartel se escala a 1312 px de alto para dejarle sitio. |
| 2026-12-07 | versión | v13 → `cartel-bad-santa_v13_4x5.png`: añadida la tilde a la Í del logo Frenesí (trazo inclinado del mismo amarillo y grosor), letras al mismo tamaño que v12. |
| 2026-12-07 | pendiente | Confirmar apellido: el cartel del oso decía "ALEX JIMÉNEZ" y el lila "ALEX GIMÉNEZ" (v01 usa GIMÉNEZ). |
