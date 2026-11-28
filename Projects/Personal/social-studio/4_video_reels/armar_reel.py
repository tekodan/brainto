#!/usr/bin/env python3
"""
Módulo 4B: Ensamblador Automático de:
  1. Un Video Individual por cada Slide del Carrusel (`videos_slides/slide_01.mp4` ... `slide_06.mp4`)
     con su fondo de Video IA real en movimiento + diseño del slide + su voz + sus subtítulos.
  2. El Video General Completo (`reel_final.mp4`) que une todos los videos de cada slide con
     toda la narración de principio a fin.
"""
import argparse
import subprocess
from pathlib import Path
import soundfile as sf
from rich.console import Console
from rich.panel import Panel

console = Console()

BASE_DIR = Path(__file__).resolve().parent.parent
FONTS_DIR = BASE_DIR / "3_imagenes_y_carruseles" / "plantillas" / "fonts"


def obtener_duracion_audio(audio_path: Path) -> float:
    info = sf.info(str(audio_path))
    return float(info.duration)


def armar_reel_proyecto(carpeta_proyecto: Path) -> Path:
    escenas_dir = carpeta_proyecto / "escenas"
    escenas_ia_dir = carpeta_proyecto / "escenas_ia"
    audios_slides_dir = carpeta_proyecto / "audios_slides"
    subs_slides_dir = carpeta_proyecto / "subtitulos_slides"
    videos_slides_dir = carpeta_proyecto / "videos_slides"
    videos_slides_dir.mkdir(parents=True, exist_ok=True)

    salida_mp4 = carpeta_proyecto / "reel_final.mp4"
    fonts_escaped = str(FONTS_DIR.resolve()).replace("\\", "/").replace(":", "\\:")

    audios_slides = sorted(audios_slides_dir.glob("slide_*.wav"))
    if not audios_slides:
        raise FileNotFoundError(f"No se encontraron audios por slide en {audios_slides_dir}")

    console.print(
        Panel(
            f"[bold cyan]🎬 Renderizando {len(audios_slides)} Videos por Slide + Video General (FFmpeg)[/bold cyan]"
        )
    )

    videos_individuales = []

    for idx, slide_wav in enumerate(audios_slides, 1):
        dur = obtener_duracion_audio(slide_wav)
        slide_mp4 = videos_slides_dir / f"slide_{idx:02d}.mp4"
        video_ia = escenas_ia_dir / f"video_ia_{idx:02d}.mp4"
        overlay_png = escenas_dir / f"overlay_slide_{idx:02d}.png"
        escena_estatica = escenas_dir / f"escena_{idx:02d}.png"
        slide_ass = subs_slides_dir / f"slide_{idx:02d}.ass"

        ass_escaped = str(slide_ass.resolve()).replace("\\", "/").replace(":", "\\:")

        if video_ia.exists() and overlay_png.exists():
            # Video IA en movimiento en bucle + Overlay gráfico del Slide + Subtítulos dinámicos + Voz
            filter_complex = (
                f"[0:v]scale=1080:1920,setsar=1[bg];"
                f"[1:v]scale=1080:1920[ov];"
                f"[bg][ov]overlay=0:0,subtitles='{ass_escaped}':fontsdir='{fonts_escaped}',format=yuv420p[vout]"
            )
            cmd_slide = [
                "ffmpeg",
                "-y",
                "-stream_loop",
                "-1",
                "-i",
                str(video_ia),
                "-i",
                str(overlay_png),
                "-i",
                str(slide_wav),
                "-filter_complex",
                filter_complex,
                "-map",
                "[vout]",
                "-map",
                "2:a",
                "-t",
                f"{dur:.3f}",
                "-r",
                "30",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                str(slide_mp4),
            ]
        else:
            # Fallback: Imagen compuesta 9:16 con zoom suave Ken Burns + Subtítulos + Voz
            fps = 30
            frames = max(1, int(round(dur * fps)))
            vf_fallback = (
                f"scale=1200:2134,"
                f"zoompan=z='min(zoom+0.0008,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"d={frames}:s=1080x1920:fps={fps},"
                f"subtitles='{ass_escaped}':fontsdir='{fonts_escaped}',"
                f"format=yuv420p"
            )
            cmd_slide = [
                "ffmpeg",
                "-y",
                "-loop",
                "1",
                "-i",
                str(escena_estatica),
                "-i",
                str(slide_wav),
                "-vf",
                vf_fallback,
                "-t",
                f"{dur:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                str(slide_mp4),
            ]

        subprocess.run(cmd_slide, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        videos_individuales.append(slide_mp4)
        console.print(f"  ✓ Video del Slide {idx:02d} ({dur:.1f}s): [green]{slide_mp4.name}[/green]")

    # Unir todos los videos individuales de los slides en el Video General (reel_final.mp4)
    concat_txt = videos_slides_dir / ".concat_list.txt"
    concat_txt.write_text(
        "\n".join(f"file '{v.resolve()}'" for v in videos_individuales) + "\n",
        encoding="utf-8",
    )

    cmd_general = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_txt),
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "18",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(salida_mp4),
    ]
    subprocess.run(cmd_general, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    concat_txt.unlink(missing_ok=True)

    console.print(f"[bold green]✓ {len(videos_individuales)} videos individuales guardados en:[/bold green] {videos_slides_dir}")
    console.print(f"[bold green]🎉 ¡Video General Completo exportado con éxito!:[/bold green] {salida_mp4}")
    return salida_mp4


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ensambla los videos por slide y el Reel general.")
    parser.add_argument("--proyecto", type=Path, required=True, help="Carpeta del proyecto")
    args = parser.parse_args()
    armar_reel_proyecto(args.proyecto)
