# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| | decisión / instalación / versión | |

## 2026-12-04
- Instalado: scipy 1.18.1 (pip) — filtros de desenfoque para el efecto. Ya disponibles: Pillow 13.0.0, numpy 2.5.3.
- Script: `03_trabajo/efecto.py` (variantes `mix` = morado+rojizo, `rojo` = más rojizo). `efecto_v01.py` guarda los parámetros de v01.
- v01: demasiado borroso y saturado, el sujeto no se reconocía. Descartado.
- v02: menos arrastre, color más contenido, sujeto legible. Enviado para revisión.
- v03: a petición del usuario, menos exagerado (menos arrastre, halo y grano; más color original). `efecto_v02.py` guarda los parámetros de v02.
- v04: mismo borroso que v03, más color (degradado más saturado, más halo y fuga superior). `efecto_v03.py` guarda v03.
