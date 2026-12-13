# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-13 | decisión | Edición por código (Python + Pillow/NumPy) sobre el flyer original: no hay generador de imágenes en el entorno. |
| 2026-12-13 | instalación | Fuentes Google Fonts (OFL): Lobster (para el "2.0", estilo caramelo) y Anton (reserva), en `03_trabajo/fuentes/`. |
| 2026-12-13 | versión | v01: fondo oscuro + viñeta + "2.0". Descartada: halo rectangular alrededor del título y "2.0" tapando la "p". |
| 2026-12-13 | versión | v02: máscara suave del título, fondo granate casi negro con viñeta y niebla roja, "2.0" en caramelo arriba a la derecha de "Top". |
| 2026-12-13 | versión | v03: "2.0" rehecho como caramelo 3D (relieve, brillo, rayas finas como el título), pegado a la "p" de "Top" con sombra de contacto. |
| 2026-12-13 | versión | v04: "2.0" como tubo de caramelo (sombreado cilíndrico con scipy, rayas que envuelven, borde oscuro, brillo húmedo), sale de detrás de la "p". Instalado scipy 1.18.1. |
| 2026-12-13 | instalación | scikit-image 0.26.0 (esqueletos para v05). |
| 2026-12-13 | versión | v05 (descartada): textura de la T mapeada sobre tipografía Lobster; el trazo grueso/fino rompía las rayas. |
| 2026-12-13 | versión | v06: "2.0" dibujado como tubo de grosor uniforme; color de raya roja/blanca, inclinación (k=-1.5) y periodo medidos del palo real de la T; volumen cilíndrico, brillo, extremos redondeados; la "p" por delante del 2. |
| 2026-12-13 | versión | Nuevo flyer del usuario "Top Secret Vol. 2" (entrada/flyer-vol2-original.jpg): mismo oscurecido de fondo que v02 → borradores/flyer-top-secret-vol2_v01.jpg. |
| 2026-12-13 | versión | flyer-top-secret-vol2_v02: fondo casi negro (curva más fuerte, viñeta y niebla reducidas), máscara del título por filas para apagar árboles y bastones. |
| 2026-12-13 | instalación | rembg[cpu] + modelo isnet-general-use (recorte automático de las letras; máscara guardada en 02_assets/generados/mascara-vol2-isnet.png). |
| 2026-12-13 | versión | flyer-top-secret-vol2_v03: fondo 100% negro; título recortado con isnet, textos blancos del original, leve resplandor rojo bajo las letras. |
