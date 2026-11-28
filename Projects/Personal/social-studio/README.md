# 🎬 Social Studio — Tu Estudio Local de Contenido con IA

Configurado a medida para tu hardware (**Intel Core i9-14900HX + 64 GB RAM + NVIDIA RTX 4060 8 GB VRAM**).

---

## 📁 Estructura del Proyecto (`~/social-studio`)

```text
~/social-studio/
├── studio.py                        # 🚀 COMANDO MAESTRO (ejecuta todo o por partes)
├── README.md                        # 📖 Esta guía rápida de uso
├── 1_guiones_ollama/
│   ├── Modelfile.creador            # Perfil de Ollama ("creador-redes")
│   └── generar_pack.py              # Crea guion, prompts, hilo de X, post LinkedIn y libera VRAM
├── 2_voz_kokoro/
│   ├── modelos/                     # Modelo Kokoro-82M v1.0 ONNX + Voces (Español/Inglés)
│   └── generar_voz.py               # Sintetizador de voz ultrarrápido (0 GB VRAM)
├── 3_imagenes_y_carruseles/
│   ├── plantillas/fonts/            # Familia tipográfica Montserrat (Regular, Bold, Black)
│   ├── generar_carrusel.py          # Crea Carrusel 4:5 (PNGs para IG + PDF para LinkedIn) y Escenas 9:16
│   ├── generar_fondos_comfy.py      # Conector automático con ComfyUI API (:8188)
│   └── instalar_comfyui.sh          # Instalador de 1 clic para ComfyUI + GGUF (Flux / SDXL)
├── 4_video_reels/
│   ├── subtitulos_whisper.py        # Faster-Whisper: Subtítulos dinámicos palabra por palabra (.ass)
│   └── armar_reel.py                # FFmpeg: Zoom Ken Burns + Voz + Subtítulos -> reel_final.mp4
└── proyectos/                       # 📦 Aquí se guardan tus contenidos listos por fecha y tema
```

---

## ⚡ Uso Rápido (1 Solo Comando)

Entra a la carpeta y ejecuta `./studio.py crear`:

```bash
cd ~/social-studio

# Crear pack completo (Reel MP4 + Carrusel IG/LinkedIn + Hilo X + Post LinkedIn)
./studio.py crear "3 errores al usar IA local en Linux y cómo evitarlos" \
  --voz em_alex \
  --estilo cyber \
  --autor "@ronin"
```

### Opciones personalizables:
* `--voz`:
  * `em_alex` (Masculina en Español, profesional y dinámica — **por defecto**)
  * `ef_dora` (Femenina en Español, clara y energética)
  * `em_santa` (Masculina en Español, voz profunda)
  * `af_heart` / `am_fenrir` (Voces virales en Inglés)
* `--estilo`:
  * `cyber` (Azul cian + violeta neón oscuro)
  * `emerald` (Verde esmeralda + tech dark)
  * `sunset` (Naranja + magenta cálido)
* `--autor`: Tu `@usuario` o marca para el encabezado del carrusel.

---

## 🧩 Uso por Módulos Individuales

Si solo quieres usar una parte o editar el guion a tu gusto antes de crear el video:

### 1. Solo generar un audio rápido con Kokoro-82M
```bash
./studio.py voz "Este es un audio generado localmente en menos de un segundo." --voz ef_dora --salida prueba.wav
```

### 2. Editar un proyecto existente y volver a renderizar el Reel y el Carrusel
Si entraste a `proyectos/<tu_proyecto>/pack_contenido.json`, cambiaste alguna frase del guion o título de slide y quieres regenerar el audio, carrusel y video:
```bash
./studio.py rearmar proyectos/20261111_... --voz em_alex --estilo emerald --autor "@ronin"
```

### 3. Activar fondos fotográficos IA con ComfyUI (Opcional)
Por defecto, el estudio genera fondos modernos de diseño con gradientes y grillas. Si quieres fotos hiperrealistas generadas por IA en cada escena del Reel:
1. Instala ComfyUI + soporte GGUF ejecutando:
   ```bash
   ./3_imagenes_y_carruseles/instalar_comfyui.sh
   ```
2. Cuando tengas ComfyUI corriendo (`python main.py --lowvram`), `studio.py` lo detectará automáticamente en el puerto `8188` y generará las imágenes de cada escena a partir de los `prompt_visual_en` que escribió Ollama.
