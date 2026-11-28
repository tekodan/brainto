# AGENTS.md — Guía de Arquitectura y Contexto para Agentes de IA (`social-studio`)

Este documento define la arquitectura, las reglas de gestión de hardware (VRAM/RAM/CPU), los contratos de datos y las convenciones de desarrollo de **`social-studio`**, el estudio local automatizado de creación de contenido multimedia para redes sociales (TikTok, Instagram Reels, YouTube Shorts, Carruseles IG/LinkedIn, X/Threads).

---

## 1. 🖥️ Especificaciones del Hardware y Reglas de Oro (CRÍTICO)

* **CPU:** Intel Core i9-14900HX (24 núcleos / 32 hilos)
* **RAM del Sistema:** 64 GB DDR5
* **GPU:** NVIDIA GeForce RTX 4060 Laptop GPU (**8 GB VRAM**)
* **Entorno Python:** `.venv` con **CPython 3.11** gestionado mediante `uv` (`/home/ronin/social-studio/.venv/bin/python`).

### ⚠️ Regla de Oro de Gestión de VRAM (8 GB Límite)
**NUNCA cargues simultáneamente el LLM de Ollama y el pipeline de generación de video/imagen en la GPU.**
El pipeline debe ejecutarse estrictamente **en cascada por fases**:
1. **Fase 1 (Ollama):** Genera el JSON estructurado con `keep_alive: 0` y al finalizar ejecuta `ollama stop <modelo>` (ver `liberar_vram_ollama()` en `1_guiones_ollama/generar_pack.py` y `asegurar_vram_libre()` en `3_imagenes_y_carruseles/generar_fondos_comfy.py`) para garantizar que los 8 GB de VRAM queden libres.
2. **Fase 2 (Kokoro-82M TTS):** Corre sobre `onnxruntime` en CPU (i9-14900HX). Consume **0 GB de VRAM** y sintetiza audio ~15x más rápido que tiempo real.
3. **Fase 3 (Video e Imagen IA en GPU):** Usa PyTorch CUDA (`torch.float16`) con **`pipe.enable_model_cpu_offload()`**, `pipe.vae.enable_slicing()` y `pipe.vae.enable_tiling()`. Esto aprovecha los **64 GB de RAM** del sistema para intercambiar sub-módulos (CLIP, UNet + MotionAdapter, VAE) sin superar ~3.5 GB de VRAM pico. Al finalizar el bucle de generación, siempre ejecutar `del pipe; gc.collect(); torch.cuda.empty_cache()`.
4. **Fase 4 (Faster-Whisper + FFmpeg):** Faster-Whisper corre con `device="cpu", compute_type="int8", cpu_threads=12` en el i9-14900HX (ultrarrápido y sin tocar VRAM). FFmpeg ensambla los clips de cada slide y el Reel general.

---

## 2. 📁 Arquitectura de Directorios y Módulos

```text
/home/ronin/social-studio/
├── AGENTS.md                        # Contexto técnico para agentes de IA (este archivo)
├── README.md                        # Guía de uso para el usuario
├── studio.py                        # CLI Maestro y orquestador de punta a punta
├── .venv/                           # Entorno Python 3.11 (uv) con PyTorch CUDA, Diffusers, Kokoro, Whisper
├── 1_guiones_ollama/
│   ├── Modelfile.creador            # Definición del modelo `creador-redes` en Ollama (basado en `telemaco:latest`)
│   └── generar_pack.py              # Consulta `/api/generate` con JSON Schema y genera `pack_contenido.json` + `RESUMEN_COPY.md`
├── 2_voz_kokoro/
│   ├── modelos/
│   │   ├── kokoro-v1.0.onnx         # Modelo Kokoro-82M v1.0 ONNX (311 MB)
│   │   └── voices-v1.0.bin          # Embeddings de voces Español (`em_alex`, `ef_dora`, `em_santa`) e Inglés
│   └── generar_voz.py               # Genera audios individuales por slide (`audios_slides/slide_XX.wav`) y general (`locucion.wav`)
├── 3_imagenes_y_carruseles/
│   ├── plantillas/fonts/            # Fuentes TTF: Montserrat-Black.ttf, Montserrat-Bold.ttf, Montserrat-Regular.ttf
│   ├── generar_fondos_comfy.py      # Motor GPU local: AnimateDiff-Lightning (4-step) + epiCRealism -> `escenas_ia/video_ia_XX.mp4` y `escena_XX.png`
│   ├── generar_carrusel.py          # Maqueta `carrusel/slide_XX.png` (1080x1350), `carrusel_linkedin.pdf` y `escenas/overlay_slide_XX.png` (1080x1920 RGBA)
│   └── instalar_comfyui.sh          # Instalador opcional de ComfyUI + ComfyUI-GGUF
├── 4_video_reels/
│   ├── subtitulos_whisper.py        # Faster-Whisper: genera subtítulos `.ass` estilo Hormozi por slide (`subtitulos_slides/`) y general
│   └── armar_reel.py                # FFmpeg: renderiza `videos_slides/slide_01.mp4 .. slide_06.mp4` y los une en `reel_final.mp4`
└── proyectos/                       # Salidas organizadas por `<YYYYMMDD_HHMM>_<slug_tema>/`
```

---

## 3. 📄 Contrato de Datos (`pack_contenido.json`)

Cada proyecto dentro de `proyectos/<id_proyecto>/` tiene como fuente de verdad el archivo `pack_contenido.json`. Si modificas el generador de guiones o añades nuevos módulos, **mantén siempre esta estructura compatible**:

```json
{
  "titulo_proyecto": "Título del proyecto",
  "hook_3_segundos": "Frase gancho inicial",
  "guion_completo_tts": "Unión de todas las narraciones habladas...",
  "carrusel": [
    {
      "slide": 1,
      "etiqueta": "GANCHO",
      "titulo": "Título corto de alto impacto",
      "cuerpo": "Texto visual secundario (12 a 22 palabras).",
      "narracion_hablada": "Lo que dice el locutor mientras se muestra este slide en video (15 a 25 palabras, sin emojis).",
      "prompt_visual_en": "Detailed English prompt for photorealistic AI video/image generation (no text)."
    }
  ],
  "escenas_reel": [
    {
      "numero": 1,
      "texto_hablado": "...",
      "titulo_pantalla": "...",
      "prompt_visual_en": "..."
    }
  ],
  "post_linkedin": "Texto completo para LinkedIn...",
  "hilo_x_threads": ["Tweet 1...", "Tweet 2..."],
  "hashtags": ["#IA", "#Tech"]
}
```

### Archivos generados dentro de cada carpeta `proyectos/<id_proyecto>/`:
* `pack_contenido.json` — Datos estructurados del proyecto.
* `RESUMEN_COPY.md` — Copia legible en Markdown lista para copiar y pegar.
* `locucion.wav` — Audio completo de todos los slides unidos (24kHz WAV).
* `audios_slides/slide_01.wav` .. `slide_06.wav` — Audio individual de cada slide.
* `escenas_ia/video_ia_01.mp4` .. `video_ia_06.mp4` — Videos generativos puros de IA en bucle suave (*boomerang* interpolado a 24fps, 1080x1920).
* `escenas_ia/escena_01.png` .. `escena_06.png` — Fotogramas fotorrealistas en 1080x1920 extraídos de cada escena IA.
* `carrusel/slide_01.png` .. `slide_06.png` — Láminas 4:5 (1080x1350) con fondo IA + sombreado cinemático + tipografía.
* `carrusel/carrusel_linkedin.pdf` — Documento PDF multipágina nativo para carruseles de LinkedIn.
* `escenas/overlay_slide_01.png` .. `overlay_slide_06.png` — Capas RGBA (1080x1920) con canal alfa translúcido para superponer sobre el video IA en movimiento.
* `subtitulos_slides/slide_01.ass` .. `slide_06.ass` — Subtítulos dinámicos palabra por palabra sincronizados con cada slide.
* `videos_slides/slide_01.mp4` .. `slide_06.mp4` — **Videos finales individuales de cada slide** (Video IA de fondo + Overlay del Slide + Subtítulos dinámicos + Voz del slide).
* `reel_final.mp4` — **Video general completo** (concatenación fluida de todos los `videos_slides/slide_XX.mp4`).

---

## 4. 🛠️ Comandos de Desarrollo y Ejecución

Siempre usar el intérprete de `.venv`:

```bash
# Ejecutar pipeline completo desde cero:
/home/ronin/social-studio/studio.py crear "Tema del contenido" --voz em_alex --estilo cyber --autor "@ronin"

# Re-generar audio, video IA, carrusel y videos de un proyecto existente (ej. tras editar pack_contenido.json):
/home/ronin/social-studio/studio.py rearmar proyectos/<carpeta_proyecto> --voz em_alex --estilo cyber --autor "@ronin"

# Re-ensamblar rápido un proyecto SIN volver a correr la GPU de video IA (reutilizando escenas_ia/ existentes):
/home/ronin/social-studio/studio.py rearmar proyectos/<carpeta_proyecto> --sin-ia

# Instalar nuevas dependencias de Python en el entorno del proyecto:
uv pip install --python /home/ronin/social-studio/.venv/bin/python <paquete>

# Actualizar el modelo de Ollama si se edita 1_guiones_ollama/Modelfile.creador:
ollama create creador-redes -f /home/ronin/social-studio/1_guiones_ollama/Modelfile.creador
```

---

## 5. 🚀 Próximas Mejoras / Ideas de Expansión (Backlog)

1. **Música de Fondo con *Audio Ducking* Automático:**
   * Crear carpeta `assets/musica/` y añadir mezcla en `4_video_reels/armar_reel.py` con filtro FFmpeg `sidechaincompress` o volumen al `0.12` para música ambiental detrás de la voz de Kokoro.
2. **Transiciones de Video y Efectos de Sonido (SFX):**
   * Añadir *whoosh* sutil en cada cambio de slide al unir `videos_slides/slide_XX.mp4` en `reel_final.mp4`.
3. **Clonación de Voz Propia (Opcional):**
   * Integrar `F5-TTS` como alternativa opcional a Kokoro cuando el usuario quiera clonar un audio de referencia propio.
4. **Nuevos Estilos y Plantillas de Marca:**
   * Permitir agregar avatar/foto de perfil circular junto al `@autor` en `3_imagenes_y_carruseles/generar_carrusel.py`.
5. **Interfaz Web Local (UI):**
   * Construir un panel ligero en Gradio o FastAPI + HTML para previsualizar, editar el texto de cada slide, regenerar un slide puntual y descargar los `.mp4` y `.png` desde el navegador.
