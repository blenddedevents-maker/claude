# LOG

## 2026-12-05
- Proyecto creado. Entradas: vídeo (HEVC 10 bits HDR HLG, 16,8 s, 30 fps) y cartel 1080x1350.
- Transcripción con whisper large-v3 (ya instalado en el proyecto anterior). Se escribe "BLENDDED" (marca) aunque Whisper oye "Blended".
  Frase dudosa: "¿Y qué, por qué se llama así?" -> subtitulado como "¿Y por qué se llama así?".
- Instalado: `opencv-python-headless` 5.1.0 (pip) para zooms, zoom-blur y difuminado en 16 bits.
- Cortes detectados: 2.03, 6.27, 10.93 s. Caída: impacto ~15.95 s.
- v01: `04_salidas/borradores/promo-semaforo_v01.mp4` (20,5 s, HEVC HDR HLG como el original).
  · Empuje lento en cada plano + punch-in en "23", "BLENDDED", "peligrosa", "Traffic", "próximo".
  · Transición zoom-blur en los 3 cortes. Temblor de cámara al caer el chico.
  · 16.15 s: difuminado progresivo + tinte morado; 16.55 s: entra el cartel con rebote, halo morado y destello; 3,7 s de cola.
  · Audio: original hasta 16,8 s + cola con la música del hueco sin voz (4.45-6.0 s) en bucle, ahogada (paso bajo) y fundida; whoosh al salir el cartel.
  · Scripts: `03_trabajo/montar.py` (vídeo) y `03_trabajo/audio.sh` (audio).
- v02 (feedback: quitar el ruido del final, más ampliaciones y reducciones; subtítulos OK):
  · Quitado el whoosh del cartel (la cola de música ahogada se mantiene).
  · Cámara por guion (`CAM` en montar.py): ~30 movimientos. Ampliaciones rápidas (0,12-0,15 s) en palabras clave
    hasta x1,32 con giro ±1°, reducciones tras los cortes (de x1,3 a x1,0), empuje de tensión antes de la caída.
    Zoom centrado al 42 % de alto para no cortar caras.
