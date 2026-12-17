# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-17 | instalación | faster-whisper 1.2.1 (modelo large-v3, CPU int8) para transcribir el catalán con tiempos por palabra |
| 2026-12-17 | instalación | Montserrat ExtraBold (github JulietaUla/Montserrat) → `03_trabajo/fonts/`, tipografía del ejemplo |
| 2026-12-17 | herramienta | FFmpeg 6.1.1-3ubuntu5 + libass para quemar subtítulos (.ass karaoke) |
| 2026-12-17 | decisión | Estilo calcado del ejemplo: mayúsculas, Montserrat ExtraBold 42 (PlayRes 720x1280), centrado, base a y≈888, sombra suave. Palabras blancas que pasan a rojo #D42A35 al decirse y se quedan rojas |
| 2026-12-17 | decisión | Sin efectos, transiciones ni filtros. Audio copiado sin recodificar; vídeo H.264 Main 720x1280 30 fps, CRF 14 (visualmente idéntico al original) |
| 2026-12-17 | versión | v01 → `04_salidas/borradores/video-subtitulado_v01.mp4`. Pendiente revisar frases dudosas de la transcripción |
| 2026-12-17 | instalación | audio-separator (modelo UVR-MDX-NET-Voc_FT) + librosa: separar voz de la música y detectar partes cantadas |
| 2026-12-17 | decisión | Usuario: NO subtitular canciones. Partes cantadas detectadas (0:06-0:09, 0:22-0:24, 0:33-0:36, 0:46-0:50, 0:54-fin) sin subtítulo. Quitado "Què, com jo?" (era letra de la canción) |
| 2026-12-17 | versión | v02 → sin canción + correcciones tras transcribir la voz aislada (pront, ací, demanar-li, voreu, Os espero) |
| 2026-12-17 | decisión | Estilo: letra 42→48, rojo más fuerte #E6101A. Karaoke: blanco → rojo al decir cada palabra |
| 2026-12-17 | decisión | Texto corregido por el usuario (frases 4, 6, 9-14, 16, 22, 23, 25, 27-29, 31). Añadido "Eh, com jo" (0:07, era habla, no canción). Frases largas partidas en dos para que no se salgan |
| 2026-12-17 | versión | v03 → `04_salidas/borradores/video-subtitulado_v03.mp4` |
| 2026-12-17 | versión | v03 aprobada por el usuario → `04_salidas/final/video-subtitulado_final.mp4` + guion |
