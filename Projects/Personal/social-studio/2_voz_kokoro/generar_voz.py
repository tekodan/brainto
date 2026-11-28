#!/usr/bin/env python3
"""
Módulo 2: Generador de Voz Ultrarrápida con Kokoro-82M (ONNX).
Genera:
  1. Un audio individual por cada slide del carrusel (`audios_slides/slide_01.wav` ... `slide_06.wav`)
  2. El audio general continuo uniendo todos los slides (`locucion.wav`)
"""
import argparse
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from rich.console import Console
from rich.panel import Panel

console = Console()

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "modelos" / "kokoro-v1.0.onnx"
VOICES_PATH = BASE_DIR / "modelos" / "voices-v1.0.bin"

VOCES_INFO = {
    "ef_dora": ("es", "Femenina (Español) - Dinámica y clara"),
    "em_alex": ("es", "Masculina (Español) - Profesional y cercana"),
    "em_santa": ("es", "Masculina (Español) - Grave / Narrador"),
    "af_heart": ("en-us", "Femenina (Inglés) - Cálida y viral"),
    "am_fenrir": ("en-us", "Masculina (Inglés) - Energética"),
    "am_adam": ("en-us", "Masculina (Inglés) - Narrador clásico"),
}


def generar_voz(
    texto: str,
    salida_wav: Path,
    voz: str = "em_alex",
    velocidad: float = 1.08,
    idioma: str | None = None,
) -> Path:
    if idioma is None:
        idioma = "es" if voz.startswith("e") else "en-us"

    kokoro = Kokoro(str(MODEL_PATH), str(VOICES_PATH))
    samples, sample_rate = kokoro.create(
        texto,
        voice=voz,
        speed=velocidad,
        lang=idioma,
    )
    silencio_final = np.zeros(int(sample_rate * 0.25), dtype=np.float32)
    samples = np.concatenate([samples, silencio_final])

    salida_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(salida_wav), samples, sample_rate)
    return salida_wav


def generar_voz_proyecto(
    carpeta_proyecto: Path,
    voz: str = "em_alex",
    velocidad: float = 1.08,
) -> Path:
    json_path = carpeta_proyecto / "pack_contenido.json"
    if not json_path.exists():
        raise FileNotFoundError(f"No se encontró {json_path}")

    idioma = "es" if voz.startswith("e") else "en-us"
    console.print(
        Panel(
            f"[bold cyan]Generando Locución por Slide + General con Kokoro-82M[/bold cyan]\n"
            f"Voz: [yellow]{voz}[/yellow] ({idioma}) | Velocidad: [green]{velocidad}x[/green]"
        )
    )

    pack = json.loads(json_path.read_text(encoding="utf-8"))
    slides = pack.get("carrusel", [])
    escenas = pack.get("escenas_reel", [])

    kokoro = Kokoro(str(MODEL_PATH), str(VOICES_PATH))
    audios_dir = carpeta_proyecto / "audios_slides"
    audios_dir.mkdir(parents=True, exist_ok=True)

    todos_los_fragmentos = []
    sample_rate = 24000

    # Extraer textos por slide (o fallback a escenas_reel si es un proyecto anterior)
    textos_slides = []
    for idx, sl in enumerate(slides, 1):
        txt = sl.get("narracion_hablada", "").strip()
        if not txt and idx <= len(escenas):
            txt = escenas[idx - 1].get("texto_hablado", "").strip()
        if not txt:
            txt = f"{sl.get('titulo', '')}. {sl.get('cuerpo', '')}".strip()
        textos_slides.append((idx, txt))

    for idx, txt in textos_slides:
        samples, sr = kokoro.create(txt, voice=voz, speed=velocidad, lang=idioma)
        sample_rate = sr
        pausa = np.zeros(int(sr * 0.25), dtype=np.float32)
        samples_con_pausa = np.concatenate([samples, pausa])

        slide_wav = audios_dir / f"slide_{idx:02d}.wav"
        sf.write(str(slide_wav), samples_con_pausa, sr)
        todos_los_fragmentos.append(samples_con_pausa)
        dur = len(samples_con_pausa) / sr
        console.print(f"  ✓ Audio Slide {idx:02d} ({dur:.1f}s): [dim]{slide_wav.name}[/dim]")

    audio_total = np.concatenate(todos_los_fragmentos)
    salida_wav = carpeta_proyecto / "locucion.wav"
    sf.write(str(salida_wav), audio_total, sample_rate)

    duracion_total = len(audio_total) / sample_rate
    console.print(f"[bold green]✓ Locución general unificada ({duracion_total:.1f}s):[/bold green] {salida_wav}")
    return salida_wav


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera voz con Kokoro-82M ONNX.")
    parser.add_argument("--proyecto", type=Path, help="Carpeta del proyecto con pack_contenido.json")
    parser.add_argument("--texto", type=str, help="Texto directo para convertir en voz")
    parser.add_argument("--salida", type=Path, default=Path("salida_voz.wav"), help="Ruta del archivo WAV de salida")
    parser.add_argument("--voz", default="em_alex", help="Voz a usar: em_alex, ef_dora, em_santa, af_heart, am_fenrir")
    parser.add_argument("--velocidad", type=float, default=1.08, help="Velocidad de lectura (default: 1.08)")
    parser.add_argument("--listar-voces", action="store_true", help="Muestra las voces disponibles")
    args = parser.parse_args()

    if args.listar_voces:
        console.print("[bold cyan]Voces recomendadas en Kokoro-82M:[/bold cyan]")
        for k, (lang, desc) in VOCES_INFO.items():
            console.print(f"  • [yellow]{k:10s}[/yellow] [{lang}] -> {desc}")
        raise SystemExit(0)

    if args.proyecto:
        generar_voz_proyecto(args.proyecto, voz=args.voz, velocidad=args.velocidad)
    elif args.texto:
        generar_voz(args.texto, args.salida, voz=args.voz, velocidad=args.velocidad)
    else:
        parser.error("Debes indicar --proyecto <carpeta> o --texto 'Tu texto'")
