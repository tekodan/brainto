#!/usr/bin/env python3
"""
Módulo 1: Generador de Pack de Contenido con Ollama.
Cada Slide del carrusel está sincronizado con su propia escena visual IA y su propia narración:
  - Slide 1..6: Tiene su etiqueta, título, texto visual, narración hablada y prompt visual en inglés.
  - Así cada slide puede exportarse como imagen PNG, como su propio video individual (slide_01.mp4)
    y todos juntos forman el video general (reel_final.mp4).
  - Libera automáticamente TODA la VRAM de Ollama al terminar para dejar libre la RTX 4060.
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
import requests
from rich.console import Console
from rich.panel import Panel

console = Console()

BASE_DIR = Path(__file__).resolve().parent.parent
PROYECTOS_DIR = BASE_DIR / "proyectos"

SCHEMA_PACK = {
    "type": "object",
    "properties": {
        "titulo_proyecto": {"type": "string"},
        "hook_3_segundos": {"type": "string"},
        "carrusel": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slide": {"type": "integer"},
                    "etiqueta": {"type": "string"},
                    "titulo": {"type": "string"},
                    "cuerpo": {"type": "string"},
                    "narracion_hablada": {
                        "type": "string",
                        "description": "Lo que dice el locutor en voz alta mientras se muestra este slide (15 a 22 palabras naturales en español, sin emojis)."
                    },
                    "prompt_visual_en": {
                        "type": "string",
                        "description": "Prompt fotográfico/cinemático en inglés describiendo personas, objetos o escenas reales (NO texto ni gráficos abstractos)."
                    }
                },
                "required": [
                    "slide",
                    "etiqueta",
                    "titulo",
                    "cuerpo",
                    "narracion_hablada",
                    "prompt_visual_en"
                ]
            }
        },
        "post_linkedin": {"type": "string"},
        "hilo_x_threads": {
            "type": "array",
            "items": {"type": "string"}
        },
        "hashtags": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "titulo_proyecto",
        "hook_3_segundos",
        "carrusel",
        "post_linkedin",
        "hilo_x_threads",
        "hashtags"
    ]
}


def liberar_vram_ollama():
    """Descarga todos los modelos activos en Ollama para dejar los 8GB de la RTX 4060 libres."""
    try:
        r = requests.get("http://localhost:11434/api/ps", timeout=5)
        if r.status_code == 200:
            modelos = r.json().get("models", [])
            for m in modelos:
                nombre = m.get("name")
                if nombre:
                    requests.post(
                        "http://localhost:11434/api/generate",
                        json={"model": nombre, "keep_alive": 0},
                        timeout=10,
                    )
    except Exception:
        pass


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9áéíóúñÁÉÍÓÚÑ\s-]", "", text.lower())
    slug = re.sub(r"[\s-]+", "_", slug).strip("_")
    tr = str.maketrans("áéíóúñ", "aeioun")
    return slug.translate(tr)[:45]


def generar_pack(tema: str, modelo: str = "creador-redes", carpeta_salida: Path | None = None) -> Path:
    if carpeta_salida is None:
        fecha = datetime.now().strftime("%Y%m%d_%H%M")
        carpeta_salida = PROYECTOS_DIR / f"{fecha}_{slugify(tema)}"
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    console.print(Panel(f"[bold cyan]Generando estrategia, slides y guiones con Ollama ({modelo})[/bold cyan]\nTema: [yellow]{tema}[/yellow]"))

    prompt = f"""Crea un pack completo de contenido viral sobre el siguiente tema:
TEMA: "{tema}"

Reglas estrictas:
1. "carrusel": Crea exactamente 6 slides. Cada slide es TANTO una lámina del carrusel COMO un capítulo en video:
   - Slide 1: Portada magnética (gancho potente).
   - Slides 2 a 5: Desarrollo práctico (1 idea clave por slide).
   - Slide 6: Conclusión y Llamado a la Acción (CTA).
2. En cada slide debes incluir:
   - "etiqueta": Ej. "GANCHO", "CLAVE 01", "EL ERROR", "SOLUCIÓN", "RESUMEN".
   - "titulo": Título corto e impactante (4 a 8 palabras).
   - "cuerpo": Texto breve de apoyo visual (12 a 22 palabras).
   - "narracion_hablada": Lo que el narrador dice en voz alta en el video de ese slide (de 15 a 25 palabras en español natural, directo, sin emojis ni paréntesis). Al unir la narración de los 6 slides debe sonar como un guion fluido de principio a fin.
   - "prompt_visual_en": Prompt en inglés para generar el fondo con IA fotorrealista o de video cinemático. Describe escenas reales concretas (ej: "cinematic shot of a developer working at night with dual monitors glowing, moody cyberpunk lighting, shallow depth of field, 8k photo"). PROHIBIDO pedir texto escrito en el prompt visual.
3. "post_linkedin": Post de autoridad bien estructurado.
4. "hilo_x_threads": Hilo de 5 tweets numerados.
"""

    url = "http://localhost:11434/api/generate"
    payload = {
        "model": modelo,
        "prompt": prompt,
        "format": SCHEMA_PACK,
        "stream": False,
        "keep_alive": 0,
        "options": {
            "temperature": 0.7,
            "num_ctx": 4096
        }
    }

    try:
        resp = requests.post(url, json=payload, timeout=300)
        resp.raise_for_status()
        raw_response = resp.json().get("response", "{}")
        pack = json.loads(raw_response)
    except Exception as e:
        console.print(f"[bold red]Error al consultar Ollama:[/bold red] {e}")
        sys.exit(1)

    # Asegurar compatibilidad hacia atrás rellenando guion_completo_tts y escenas_reel
    slides = pack.get("carrusel", [])
    pack["guion_completo_tts"] = " ".join(s.get("narracion_hablada", "").strip() for s in slides)
    pack["escenas_reel"] = [
        {
            "numero": s.get("slide", idx),
            "texto_hablado": s.get("narracion_hablada", ""),
            "titulo_pantalla": s.get("titulo", ""),
            "prompt_visual_en": s.get("prompt_visual_en", ""),
        }
        for idx, s in enumerate(slides, 1)
    ]

    liberar_vram_ollama()

    json_path = carpeta_salida / "pack_contenido.json"
    json_path.write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        f"# 📦 Pack de Contenido: {pack.get('titulo_proyecto', tema)}",
        f"**Fecha:** {datetime.now().strftime('%Y-%m-%d %H:%M')} | **Modelo:** `{modelo}`\n",
        "---",
        "## 🎠🎬 1. Slides del Carrusel + Videos por Slide",
        f"**🔥 Hook:** {pack.get('hook_3_segundos', '')}\n",
    ]
    for sl in slides:
        md_lines.append(f"### Slide {sl.get('slide')} [{sl.get('etiqueta', '')}]: {sl.get('titulo')}")
        md_lines.append(f"- **Texto en Slide:** {sl.get('cuerpo')}")
        md_lines.append(f"- **🎙️ Narración del Video:** \"{sl.get('narracion_hablada')}\"")
        md_lines.append(f"- **🎨 Prompt Visual IA:** `{sl.get('prompt_visual_en')}`\n")

    md_lines.append("\n---\n## 💼 2. Post para LinkedIn\n")
    md_lines.append(pack.get("post_linkedin", ""))

    md_lines.append("\n---\n## 🧵 3. Hilo para X (Twitter) / Threads\n")
    for idx, t in enumerate(pack.get("hilo_x_threads", []), 1):
        md_lines.append(f"**[{idx}]** {t}\n")

    md_lines.append("\n---\n## #️⃣ Hashtags\n")
    md_lines.append(" ".join(pack.get("hashtags", [])))

    md_path = carpeta_proyecto_md = carpeta_salida / "RESUMEN_COPY.md"
    carpeta_proyecto_md.write_text("\n".join(md_lines), encoding="utf-8")

    console.print(f"[bold green]✓ Guiones, slides y prompts IA guardados en:[/bold green] {carpeta_salida}")
    console.print("  • [dim]VRAM de Ollama liberada al 100% para dar paso a la GPU de Imagen/Video[/dim]")
    return carpeta_salida


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera pack de contenido para redes con Ollama.")
    parser.add_argument("tema", help="Tema o idea para el contenido")
    parser.add_argument("--modelo", default="creador-redes", help="Modelo de Ollama a usar")
    parser.add_argument("--carpeta", type=Path, default=None, help="Carpeta destino opcional")
    args = parser.parse_args()
    generar_pack(args.tema, args.modelo, args.carpeta)
