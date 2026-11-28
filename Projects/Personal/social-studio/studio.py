#!/home/ronin/social-studio/.venv/bin/python
"""
=============================================================================
🎬 SOCIAL STUDIO CLI — Creador Local de Contenido para Redes Sociales
=============================================================================
Pipeline completo por fases (optimizado para i9-14900HX + 64GB RAM + RTX 4060 8GB):
  Fase 1: Guion, Copywriting, Slides y Prompts Visuales (Ollama + liberación VRAM)
  Fase 2: Locución Ultrarrápida por Slide y General (Kokoro-82M ONNX)
  Fase 3: Videos e Imágenes IA Reales en tu RTX 4060 (AnimateDiff-Lightning + epiCRealism)
          + Maquetado de Carrusel (PNG + PDF) y Capas 9:16
  Fase 4: Subtítulos Dinámicos Palabra por Palabra (Faster-Whisper)
          + Video Individual por cada Slide (slide_01.mp4 .. slide_06.mp4)
          + Video General Completo (reel_final.mp4)
"""
import argparse
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "1_guiones_ollama"))
sys.path.insert(0, str(BASE_DIR / "2_voz_kokoro"))
sys.path.insert(0, str(BASE_DIR / "3_imagenes_y_carruseles"))
sys.path.insert(0, str(BASE_DIR / "4_video_reels"))

from generar_pack import generar_pack
from generar_voz import generar_voz_proyecto, generar_voz, VOCES_INFO
from generar_fondos_comfy import generar_fondos_ia
from generar_carrusel import generar_carrusel_proyecto
from subtitulos_whisper import generar_subtitulos_ass
from armar_reel import armar_reel_proyecto

console = Console()


def mostrar_tabla_resumen(carpeta: Path, mp4_path: Path, audio_wav: Path):
    tabla = Table(title="📦 Archivos Listos para Publicar", show_header=True, header_style="bold cyan")
    tabla.add_column("Red Social / Uso", style="yellow")
    tabla.add_column("Archivo / Carpeta Generada", style="green")
    tabla.add_row("🎬 Video General Completo (Todos los slides)", str(mp4_path))
    tabla.add_row("🎞️ Videos Individuales por cada Slide (MP4)", str(carpeta / "videos_slides"))
    tabla.add_row("🎥 Clips de Video IA Puros (Sin texto)", str(carpeta / "escenas_ia"))
    tabla.add_row("🎠 Instagram Carrusel con Fotos IA (PNG)", str(carpeta / "carrusel"))
    tabla.add_row("📄 LinkedIn Carrusel Nativo (PDF)", str(carpeta / "carrusel" / "carrusel_linkedin.pdf"))
    tabla.add_row("📝 Posts LinkedIn + Hilo X/Threads + Copy", str(carpeta / "RESUMEN_COPY.md"))
    tabla.add_row("🎙️ Audios por Slide + Locución General", str(audio_wav))
    console.print("\n")
    console.print(tabla)


def comando_crear_todo(args):
    console.print(
        Panel.fit(
            "[bold magenta]🚀 INICIANDO PIPELINE COMPLETO DE SOCIAL STUDIO (CON VIDEO IA)[/bold magenta]\n"
            f"Tema: [bold yellow]{args.tema}[/bold yellow] | Voz: [cyan]{args.voz}[/cyan] | Estilo: [green]{args.estilo}[/green]",
            border_style="magenta",
        )
    )

    # 1. Guion y Copy con Ollama (y libera VRAM)
    carpeta = generar_pack(args.tema, modelo=args.modelo)

    # 2. Locución por slide + general con Kokoro-82M
    audio_wav = generar_voz_proyecto(carpeta, voz=args.voz, velocidad=args.velocidad)

    # 3. Videos + Fotos IA Reales en la RTX 4060 + Carrusel PNG/PDF + Capas 9:16
    if not args.sin_ia:
        generar_fondos_ia(carpeta)
    generar_carrusel_proyecto(carpeta, tema_color=args.estilo, autor=args.autor)

    # 4. Subtítulos palabra por palabra por slide + Videos individuales por slide + Video general
    ass_path = carpeta / "subtitulos.ass"
    generar_subtitulos_ass(audio_wav, ass_path, modelo_whisper=args.whisper)
    mp4_path = armar_reel_proyecto(carpeta)

    mostrar_tabla_resumen(carpeta, mp4_path, audio_wav)


def main():
    parser = argparse.ArgumentParser(
        description="Social Studio CLI - Tu estudio local de contenido para redes sociales."
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    # Subcomando: crear (Pipeline completo)
    p_crear = sub.add_parser("crear", help="Crea TODO el pack (Guion + Voz + Videos IA por Slide + Carrusel + Video General)")
    p_crear.add_argument("tema", help="Idea o tema del contenido")
    p_crear.add_argument("--voz", default="em_alex", help="Voz Kokoro: em_alex, ef_dora, em_santa, af_heart")
    p_crear.add_argument("--velocidad", type=float, default=1.08, help="Velocidad de voz (default: 1.08)")
    p_crear.add_argument("--estilo", default="cyber", choices=["cyber", "emerald", "sunset"], help="Paleta visual")
    p_crear.add_argument("--autor", default="@ronin", help="Tu @usuario para firmar el carrusel")
    p_crear.add_argument("--modelo", default="creador-redes", help="Modelo Ollama (default: creador-redes)")
    p_crear.add_argument("--whisper", default="base", help="Modelo Faster-Whisper: base, small, large-v3-turbo")
    p_crear.add_argument("--sin-ia", action="store_true", help="Usar fondos gráficos rápidos en vez de Video IA GPU")

    # Subcomando: voces
    sub.add_parser("voces", help="Muestra las voces disponibles en Kokoro-82M")

    # Subcomando: voz-rapida
    p_voz = sub.add_parser("voz", help="Convierte un texto suelto en archivo de voz WAV")
    p_voz.add_argument("texto", help="Texto a locutar")
    p_voz.add_argument("--voz", default="em_alex", help="Voz Kokoro (em_alex, ef_dora, em_santa)")
    p_voz.add_argument("--salida", type=Path, default=Path("locucion_suelta.wav"), help="Archivo WAV destino")

    # Subcomando: rearmar (re-renderiza carrusel, videos IA por slide y video general de un proyecto existente)
    p_re = sub.add_parser("rearmar", help="Genera videos IA, carrusel, videos por slide y video general de un proyecto")
    p_re.add_argument("proyecto", type=Path, help="Ruta a la carpeta en proyectos/...")
    p_re.add_argument("--voz", default="em_alex")
    p_re.add_argument("--estilo", default="cyber", choices=["cyber", "emerald", "sunset"])
    p_re.add_argument("--autor", default="@ronin")
    p_re.add_argument("--sin-ia", action="store_true", help="Omitir generación de video IA en GPU")

    args = parser.parse_args()

    if args.comando == "crear":
        comando_crear_todo(args)
    elif args.comando == "voces":
        for k, (lang, desc) in VOCES_INFO.items():
            console.print(f"  • [bold yellow]{k:10s}[/bold yellow] [{lang}] -> {desc}")
    elif args.comando == "voz":
        generar_voz(args.texto, args.salida, voz=args.voz)
    elif args.comando == "rearmar":
        audio_wav = generar_voz_proyecto(args.proyecto, voz=args.voz)
        if not args.sin_ia:
            generar_fondos_ia(args.proyecto)
        generar_carrusel_proyecto(args.proyecto, tema_color=args.estilo, autor=args.autor)
        generar_subtitulos_ass(audio_wav, args.proyecto / "subtitulos.ass", modelo_whisper="base")
        mp4_path = armar_reel_proyecto(args.proyecto)
        mostrar_tabla_resumen(args.proyecto, mp4_path, audio_wav)


if __name__ == "__main__":
    main()
