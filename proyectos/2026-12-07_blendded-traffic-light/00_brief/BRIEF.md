# BRIEF — BLENDDED · Traffic Light Party (cartel)

Estado: **en ejecución** (2026-12-07). Usuario: "haz lo que sea pero que quede bien y no se note que es IA".

## 1. Qué es
Cartel de campaña 4:5 para la TRAFFIC LIGHT PARTY de BLENDDED: nightlife premium + underground editorial, con los tres colores del semáforo como protagonistas conceptuales, sin dibujar el típico semáforo con tres círculos.

## 2. Para qué y para quién
- Publicación en el Instagram oficial de BLENDDED (feed 4:5) y lectura en móvil.
- Público joven de ocio nocturno (Vinaròs y alrededores).
- Objetivo: que en 2 segundos se entienda "BLENDDED + Traffic Light Party", y que la pieza parezca de una marca de eventos consolidada.

## 3. Textos (únicos permitidos, sin añadir nada)
| Bloque | Texto exacto |
|---|---|
| Marca | Logotipo original BLENDDED (archivo del usuario, intacto) |
| Título | TRAFFIC LIGHT PARTY |
| Fecha | 23/12 (el usuario pide este formato) |
| Día y hora | MIÉRCOLES · 00:00H |
| Lugar | FRENESÍ · VINARÒS (local: FRENESÍ CLUB) |
| Line up | MARC PADILLA · SERGI MORA · ALEX GIMÉNEZ |
| CTA | ENTRADAS EN BLENDDED.ES |
| Edad | +16 (confirmado) |

Comprobado: el 23/12/2026 es **miércoles**. Tildes obligatorias: FRENESÍ, VINARÒS (acento grave), GIMÉNEZ.

## 4. Estilo y tono
- Palabras clave: exclusividad, noche, música, energía, juventud, personalidad, profesionalidad.
- Paleta: negro profundo, gris carbón, blanco frío + rojo intenso / ámbar cálido / verde luminoso, equilibrados. **Sin morado dominante.**
- Color "físico": luz real (lentes, reflejos, asfalto mojado), nunca círculos planos.
- Tipografía: máx. 2–3 familias. Principal: grotesca/sans contundente de gran formato. Secundaria: condensada limpia para datos.
- Nada futurista, nada de cromados, destellos, humo excesivo, semáforo 3D artificial ni plantilla de discoteca.

## 5. Dirección creativa propuesta (a elegir)

**A · "LENTE" (recomendada).** Tres macros fotográficas de las lentes reales de un semáforo (textura Fresnel, gotas de lluvia, bordes del parasol) apiladas en vertical en el orden rojo/ámbar/verde, como tres bandas editoriales cortadas por una retícula. El orden vertical se reconoce al instante como semáforo sin dibujarlo. Título enorme en blanco frío atravesando las bandas; el color lo pone la luz, no la tipografía. Line up en columna con el mismo peso para los tres.

**B · "CRUCE".** Fotografía cinematográfica de un cruce urbano mojado de noche, cámara baja a ras de asfalto: el semáforo queda desenfocado arriba y los tres colores se derraman como reflejos largos sobre el suelo. Mucho espacio negativo arriba para el título; info anclada abajo con alineación a la izquierda.

**C · "ESTADO".** Pieza tipográfica: retrato nocturno con la misma escena iluminada tres veces (rojo, ámbar, verde) en tres franjas, y cada franja lleva su estado en pequeño (no disponible / depende / disponible). Más conceptual y "de campaña", pero añade textos (habría que aprobarlos expresamente).

## 6. Entregables
| Archivo | Formato | Medidas | Notas |
|---|---|---|---|
| cartel-traffic-light_v01.png | PNG | 1080 × 1350 | Borrador de dirección |
| cartel-traffic-light_vNN.png | PNG + JPG | 1080 × 1350 | Iteraciones |
| final/ | PNG + JPG (+ versión @2x 2160 × 2700) | | Solo tras aprobación |
| 03_trabajo/ | Fuente editable (HTML/SVG + escena/foto) | | Para reutilizar en stories |

## 7. Material disponible / necesario
- [ ] **Logotipo original BLENDDED** (SVG o PNG transparente en alta) → `02_assets/entrada/` — **bloqueante**.
- [ ] Las dos imágenes de referencia → `01_referencias/visual/` (para analizarlas; no se copiarán).
- [ ] Fotografía de fondo: ver decisión §9.2.
- [ ] Confirmación del +16.

## 8. Herramientas previstas
- Composición y tipografía: HTML/CSS + Playwright para exportar a píxel exacto (tipografía real, nada de texto generado por IA).
- Fuentes con licencia libre (Google Fonts / Fontshare), p. ej. principal grotesca tipo *Archivo / Familjen Grotesk / Space Grotesk ext.* + condensada tipo *Barlow Condensed / Archivo Narrow*.
- Imagen: según §9.2 (foto del usuario, render fotorrealista en Blender Cycles, o foto de banco con licencia libre).
- Retoque y grano fotográfico: ImageMagick / Python (Pillow, NumPy).

## 9. Decisiones tomadas
1. Dirección: variante de A/B → fotografía nocturna de un semáforo real bajo la lluvia, cámara baja, las tres luces encendidas; tipografía editorial en la columna izquierda.
2. Fotografía: render fotorrealista propio en Blender Cycles (sin IA generativa, sin banco de imágenes).
3. +16 confirmado.
4. Fiesta: noche del 23 al 24. Se muestra "23/12 · MIÉRCOLES 00:00H".
5. **Toque navideño** (petición posterior): alumbrado navideño real en la escena — guirnaldas de bombillas cálidas cruzando la calle (desenfocadas) y tira de microluces enrollada al poste. Sin nieve, gorros ni textos extra. El rojo/verde del semáforo refuerza la Navidad.
6. Logo FRENESÍ (aportado por el usuario) junto a VINARÒS en la base.
7. Tipografía: Archivo (variable, OFL) — título 900 / anchura 62; fecha 300; datos 600–800. Una sola familia + logotipos.

## 10. Criterio de éxito
Checklist del encargo (§15): BLENDDED reconocible, Traffic Light Party legible en 2 s, tres colores equilibrados, textos y fecha sin errores, logotipo intacto, lectura perfecta en móvil, aspecto de campaña real y no de IA.
