# LOG del proyecto

| Fecha | Tipo | Detalle |
|---|---|---|
| 2026-12-15 | decisión | Encargo: quitar el vaso a la chica y poner su mano en la cintura del chico; no tocar nada más. |
| 2026-12-15 | decisión | Opción elegida: edición con IA (API de Gemini) + composición solo en la zona enmascarada. Pendiente de clave API (formulario rechazado). Alternativa: modelo local de Stable Diffusion (requiere permitir huggingface.co). |
| 2026-12-15 | entrada | Foto original guardada en 02_assets/entrada/img-8761_original.jpg (1450x2576). |
| 2026-12-15 | instalación | torch 2.15.0, diffusers 0.43.0, transformers 5.27.1, accelerate, safetensors, opencv-python-headless (pip, PyPI). Modelo stable-diffusion-v1-5/stable-diffusion-inpainting (fp16, Hugging Face). |
| 2026-12-15 | decisión | Red del entorno: añadidos huggingface.co y sus CDN (cdn-lfs, xethub, us.aws.cdn.hf.co). |
| 2026-12-15 | decisión | SD 1.5 en CPU descartado: genera manos deformes y objetos extraños (pruebas no guardadas). |
| 2026-12-15 | decisión | Vaso: relleno clásico OpenCV guiado por píxeles oscuros + grano (03_trabajo/quitar_vaso.py). Mano: se reutiliza la mano real de ella, recortada y colocada en la cintura de él (03_trabajo/mover_mano.py, dx=-540 dy=-40). Solo cambia la zona x546-1279, y1671-2045. |
| 2026-12-15 | versión | 04_salidas/borradores/foto-concierto_v01.jpg |
