# LOG

## 2026-12-03
- Proyecto creado. Entrada: `02_assets/entrada/video-original.mov` (HEVC 10-bit HDR HLG, 7,6 s).
- Instalado: `openai-whisper` (pip, modelos medium y large-v3) para transcribir. faster-whisper descartado (HuggingFace bloqueado).
  Se añadió `openaipublic.azureedge.net` a la red del entorno (con aprobación).
- Instalado: `fonttools` + `brotli` (pip) para convertir Playfair Display (npm @fontsource, licencia OFL) a TTF.
- Decisión: convertir HDR a SDR bt709 (zscale + tonemap mobius) para que el color se vea igual en todas las apps.
- Transcripción: la música tapa la voz. Solo "Sí, perdona, ¿qué decías?" es segura; frases 1 y 3 son interpretación.
- v01: `04_salidas/borradores/video-subtitulado_v01.mp4` — Playfair Display 900 a 50 px, píldora morada oscura
  con halo, destello en la esquina, palabra clave en lavanda, entrada con rebote. Script: `03_trabajo/subtitular.py`.
- v02 (feedback: "solo letras y más pequeños"): sin cápsula ni destello; letra 38 px (antes 50), blanca con
  contorno morado oscuro, sombra corta y brillo morado tipo logo. Lavanda en la palabra clave se mantiene.
- v03: frase 3 corregida por el usuario -> "Me pones un Jäger Red Bull, porfa" (Jäger Red Bull en lavanda). Frase 1 pendiente de confirmar.
- v04 (feedback: dejar la imagen como el original): sin conversión a SDR. Se mantiene HEVC 10 bits HDR HLG bt2020
  (x265 crf 14, ~10 Mbps, audio copiado tal cual). Solo los subtítulos se pasan de sRGB a HLG (blanco 203 nits).
  Fidelidad fuera de subtítulos: PSNR 52 dB frente al original (visualmente idéntico). Se pierde la capa Dolby Vision del iPhone.
- v05 (feedback: letra como `01_referencias/visual/estilo-subtitulos-tiktok.jpg`): Montserrat Black (OFL, npm @fontsource)
  en MAYÚSCULAS, 40 px, blanca con borde oscuro y sombra dura; palabra clave en morado de marca (#A55FFF) en vez de rojo.
  Se mantiene HDR del original.
- v06: frase 3 -> "Ponme un Jäger Red Bull, porfa" (corrección del usuario).
