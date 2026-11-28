#!/usr/bin/env python3
"""
Módulo 4A: Subtítulos Dinámicos Palabra por Palabra (Estilo Hormozi / TikTok)
usando Faster-Whisper + formato ASS (1080x1920).

Genera:
  1. Subtítulos individuales para el video de cada slide (`subtitulos_slides/slide_01.ass` ... `slide_06.ass`)
  2. Subtítulos generales (`subtitulos.ass`)
"""
import argparse
from pathlib import Path
from faster_whisper import WhisperModel
from rich.console import Console
from rich.panel import Panel

console = Console()


def format_ass_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hormozi,Montserrat Black,72,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,6,3,2,70,70,320,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def transcribir_a_ass(
    model: WhisperModel,
    audio_path: Path,
    salida_ass: Path,
    idioma: str = "es",
    palabras_por_bloque: int = 3,
) -> int:
    segments, _ = model.transcribe(
        str(audio_path),
        language=idioma,
        word_timestamps=True,
        vad_filter=True,
    )

    words = []
    for seg in segments:
        if seg.words:
            for w in seg.words:
                clean_w = w.word.strip()
                if clean_w:
                    words.append({"word": clean_w.upper(), "start": w.start, "end": w.end})

    eventos = []
    for i in range(0, len(words), palabras_por_bloque):
        chunk = words[i : i + palabras_por_bloque]
        for idx_active, active_w in enumerate(chunk):
            t_start = format_ass_time(active_w["start"])
            if idx_active + 1 < len(chunk):
                t_end = format_ass_time(chunk[idx_active + 1]["start"])
            elif i + palabras_por_bloque < len(words):
                t_end = format_ass_time(min(active_w["end"] + 0.15, words[i + palabras_por_bloque]["start"]))
            else:
                t_end = format_ass_time(active_w["end"] + 0.20)

            partes_texto = []
            for idx_w, w_item in enumerate(chunk):
                if idx_w == idx_active:
                    partes_texto.append(
                        r"{\c&H0000EAFF&\fscx108\fscy108}" + w_item["word"] + r"{\c&H00FFFFFF&\fscx100\fscy100}"
                    )
                else:
                    partes_texto.append(w_item["word"])

            linea_ass = " ".join(partes_texto)
            eventos.append(f"Dialogue: 0,{t_start},{t_end},Hormozi,,0,0,0,,{linea_ass}")

    salida_ass.parent.mkdir(parents=True, exist_ok=True)
    salida_ass.write_text(ASS_HEADER + "\n".join(eventos) + "\n", encoding="utf-8")
    return len(words)


def generar_subtitulos_ass(
    audio_path: Path,
    salida_ass: Path,
    modelo_whisper: str = "base",
    idioma: str = "es",
    palabras_por_bloque: int = 3,
) -> Path:
    carpeta_proyecto = audio_path.parent
    audios_slides_dir = carpeta_proyecto / "audios_slides"
    subs_slides_dir = carpeta_proyecto / "subtitulos_slides"

    console.print(
        Panel(
            f"[bold cyan]Generando Subtítulos Dinámicos por Slide (Faster-Whisper: {modelo_whisper})[/bold cyan]"
        )
    )

    model = WhisperModel(modelo_whisper, device="cpu", compute_type="int8", cpu_threads=12)

    if audios_slides_dir.exists():
        subs_slides_dir.mkdir(parents=True, exist_ok=True)
        for slide_wav in sorted(audios_slides_dir.glob("slide_*.wav")):
            slide_ass = subs_slides_dir / f"{slide_wav.stem}.ass"
            n_w = transcribir_a_ass(model, slide_wav, slide_ass, idioma, palabras_por_bloque)
            console.print(f"  ✓ Subtítulos {slide_wav.stem} ({n_w} palabras)")

    total_w = transcribir_a_ass(model, audio_path, salida_ass, idioma, palabras_por_bloque)
    console.print(f"[bold green]✓ Subtítulos generales ({total_w} palabras) guardados en:[/bold green] {salida_ass}")
    return salida_ass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera subtítulos dinámicos .ass con Faster-Whisper.")
    parser.add_argument("--proyecto", type=Path, help="Carpeta del proyecto")
    parser.add_argument("--audio", type=Path, help="Ruta a archivo WAV/MP3")
    parser.add_argument("--salida", type=Path, help="Ruta de salida .ass")
    parser.add_argument("--modelo", default="base", help="Modelo Whisper: base, small, medium, large-v3-turbo")
    args = parser.parse_args()

    if args.proyecto:
        audio = args.proyecto / "locucion.wav"
        salida = args.proyecto / "subtitulos.ass"
    elif args.audio:
        audio = args.audio
        salida = args.salida or args.audio.with_suffix(".ass")
    else:
        parser.error("Indica --proyecto <carpeta> o --audio <archivo.wav>")

    generar_subtitulos_ass(audio, salida, modelo_whisper=args.modelo)
