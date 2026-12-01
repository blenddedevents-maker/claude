# BRIEF — Foto 2CV en el puerto, acabado de cámara profesional

Estado: **borrador** (2026-12-01) — pendiente de elegir look

## 1. Qué es
Retocar la foto del usuario junto al Citroën 2CV para que parezca hecha con una cámara profesional.

## 2. Para qué y para quién
Uso personal / redes.

## 3. Estilo y tono
Simular réflex + objetivo luminoso (~85mm f/1.8): sujeto y 2CV nítidos, fondo con bokeh progresivo según distancia.
Look a elegir entre: editorial (natural), cine cálido, film analógico.

## 4. Entregables
| Archivo | Formato | Medidas | Notas |
|---|---|---|---|
| foto-2cv_<look>_vNN.jpg | JPG calidad 95 | 1932×2576 (resolución original) | |

## 5. Material disponible
`02_assets/entrada/foto-2cv-puerto_original.jpg`

## 6. Herramientas
Python + OpenCV (revelado), rembg/isnet (máscara). Script: `03_trabajo/revelar.py`.

## 7. Restricciones
Matrícula visible. No alterar a la persona (solo nitidez/color).

## 8. Criterio de éxito
Que no se note el truco: sin halos en bordes, desenfoque creíble.
