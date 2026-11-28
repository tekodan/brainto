#!/usr/bin/env python3
"""
Módulo 3B: Maquetador de Carruseles (Instagram 1080x1350 PNG + LinkedIn PDF)
y Capas Visuales 9:16 (1080x1920) sobre Videos/Fotos Reales de IA.

Integra automáticamente las fotos y videos reales generados por tu RTX 4060
en `escenas_ia/` con un sombreado cinemático y tipografía Montserrat.
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from rich.console import Console
from rich.panel import Panel

console = Console()

BASE_DIR = Path(__file__).resolve().parent
FONTS_DIR = BASE_DIR / "plantillas" / "fonts"

FONT_BLACK = FONTS_DIR / "Montserrat-Black.ttf"
FONT_BOLD = FONTS_DIR / "Montserrat-Bold.ttf"
FONT_REG = FONTS_DIR / "Montserrat-Regular.ttf"

TEMAS = {
    "cyber": {
        "bg_top": (12, 15, 29),
        "bg_bottom": (6, 8, 16),
        "glow_1": (0, 210, 255),
        "glow_2": (138, 43, 226),
        "accent": (0, 240, 255),
        "text_main": (250, 252, 255),
        "text_muted": (215, 225, 240),
    },
    "emerald": {
        "bg_top": (10, 24, 20),
        "bg_bottom": (5, 12, 10),
        "glow_1": (16, 185, 129),
        "glow_2": (6, 182, 212),
        "accent": (52, 211, 153),
        "text_main": (245, 252, 248),
        "text_muted": (205, 230, 220),
    },
    "sunset": {
        "bg_top": (26, 13, 24),
        "bg_bottom": (12, 7, 14),
        "glow_1": (249, 115, 22),
        "glow_2": (236, 72, 153),
        "accent": (251, 146, 60),
        "text_main": (255, 250, 245),
        "text_muted": (235, 215, 220),
    },
}


def cargar_fuente(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def crear_sombreado_cinematico(width: int, height: int) -> Image.Image:
    """Crea una máscara RGBA que oscurece suavemente arriba y abajo pero deja ver la imagen/video IA."""
    grad = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(grad)
    for y in range(height):
        rel = y / height
        # Más oscuro en el tercio superior (donde va el texto del slide) y abajo (subtítulos)
        if rel < 0.55:
            alpha = int(175 - (rel * 70))
        else:
            alpha = int(135 + ((rel - 0.55) * 160))
        alpha = max(95, min(215, alpha))
        draw.line([(0, y), (width, y)], fill=(6, 9, 18, alpha))
    return grad


def recorte_central(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Escala y recorta al centro manteniendo proporción sin deformar."""
    src_w, src_h = img.size
    scale = max(target_w / src_w, target_h / src_h)
    new_w, new_h = int(src_w * scale), int(src_h * scale)
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def crear_fondo_moderno(width: int, height: int, paleta: dict, seed_offset: int = 0) -> Image.Image:
    base = Image.new("RGB", (width, height), paleta["bg_bottom"])
    draw = ImageDraw.Draw(base)
    r1, g1, b1 = paleta["bg_top"]
    r2, g2, b2 = paleta["bg_bottom"]
    for y in range(height):
        t = y / height
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    glow = Image.new("RGB", (width, height), (0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    ox1 = int(width * (0.8 if seed_offset % 2 == 0 else 0.2))
    oy1 = int(height * 0.22)
    rad = int(min(width, height) * 0.42)
    gdraw.ellipse([ox1 - rad, oy1 - rad, ox1 + rad, oy1 + rad], fill=paleta["glow_1"])
    glow = glow.filter(ImageFilter.GaussianBlur(radius=int(min(width, height) * 0.22)))
    return Image.blend(base, glow, alpha=0.22)


def dibujar_texto_multilinea(
    draw: ImageDraw.ImageDraw,
    texto: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    x: int,
    y: int,
    fill: tuple,
    line_spacing: int = 16,
    sombra: bool = True,
) -> int:
    palabras = texto.split()
    lineas = []
    actual = ""
    for p in palabras:
        prueba = f"{actual} {p}".strip()
        bbox = draw.textbbox((0, 0), prueba, font=font)
        if (bbox[2] - bbox[0]) <= max_width or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)

    curr_y = y
    for linea in lineas:
        if sombra:
            draw.text((x + 3, curr_y + 3), linea, font=font, fill=(0, 0, 0, 220))
        draw.text((x, curr_y), linea, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), linea, font=font)
        curr_y += (bbox[3] - bbox[1]) + line_spacing
    return curr_y


def generar_carrusel_proyecto(
    carpeta_proyecto: Path,
    tema_color: str = "cyber",
    autor: str = "@tu_marca",
) -> Path:
    json_path = carpeta_proyecto / "pack_contenido.json"
    pack = json.loads(json_path.read_text(encoding="utf-8"))
    slides = pack.get("carrusel", [])
    paleta = TEMAS.get(tema_color, TEMAS["cyber"])

    out_dir = carpeta_proyecto / "carrusel"
    out_dir.mkdir(parents=True, exist_ok=True)
    escenas_dir = carpeta_proyecto / "escenas"
    escenas_dir.mkdir(parents=True, exist_ok=True)
    escenas_ia_dir = carpeta_proyecto / "escenas_ia"

    width, height = 1080, 1350  # 4:5 Instagram / LinkedIn
    w_reel, h_reel = 1080, 1920  # 9:16 Video Vertical
    pad_x = 85
    max_w = width - (pad_x * 2)

    f_tag = cargar_fuente(FONT_BOLD, 27)
    f_title_cover = cargar_fuente(FONT_BLACK, 64)
    f_title = cargar_fuente(FONT_BLACK, 54)
    f_body = cargar_fuente(FONT_BOLD, 36)
    f_footer = cargar_fuente(FONT_BOLD, 25)

    imagenes_pdf = []
    total = len(slides)

    sombreado_4_5 = crear_sombreado_cinematico(width, height)
    sombreado_9_16 = crear_sombreado_cinematico(w_reel, h_reel)

    console.print(
        Panel(
            f"[bold cyan]Maquetando Carrusel ({total} slides) + Capas de Video sobre IA[/bold cyan]\n"
            f"Estilo: [yellow]{tema_color}[/yellow] | Autor: [green]{autor}[/green]"
        )
    )

    for idx, sl in enumerate(slides, 1):
        ia_img_path = escenas_ia_dir / f"escena_{idx:02d}.png"
        if ia_img_path.exists():
            raw_ia = Image.open(ia_img_path).convert("RGB")
            bg_4_5 = recorte_central(raw_ia, width, height).convert("RGBA")
            img_rgba = Image.alpha_composite(bg_4_5, sombreado_4_5)
        else:
            bg_4_5 = crear_fondo_moderno(width, height, paleta, seed_offset=idx).convert("RGBA")
            img_rgba = bg_4_5

        draw = ImageDraw.Draw(img_rgba)

        # Top bar: Autor + Contador
        draw.text((pad_x, 65), autor.upper(), font=f_footer, fill=paleta["text_muted"])
        contador = f"{idx:02d} / {total:02d}"
        cbbox = draw.textbbox((0, 0), contador, font=f_footer)
        draw.text((width - pad_x - (cbbox[2] - cbbox[0]), 65), contador, font=f_footer, fill=paleta["accent"])

        # Etiqueta pill con fondo translúcido oscuro
        etiqueta = sl.get("etiqueta", f"SLIDE {idx}").upper()
        tbbox = draw.textbbox((0, 0), etiqueta, font=f_tag)
        tw, th = tbbox[2] - tbbox[0], tbbox[3] - tbbox[1]
        pill_y = 145
        draw.rounded_rectangle(
            [pad_x, pill_y, pad_x + tw + 44, pill_y + th + 26],
            radius=14,
            fill=(10, 14, 26, 200),
            outline=paleta["accent"],
            width=3,
        )
        draw.text((pad_x + 22, pill_y + 10), etiqueta, font=f_tag, fill=paleta["accent"])

        # Título principal
        titulo = sl.get("titulo", "")
        fuente_t = f_title_cover if idx == 1 else f_title
        next_y = dibujar_texto_multilinea(
            draw,
            titulo,
            fuente_t,
            max_w,
            pad_x,
            pill_y + th + 55,
            paleta["text_main"],
            line_spacing=18,
        )

        # Línea separadora de acento
        draw.rounded_rectangle(
            [pad_x, next_y + 20, pad_x + 140, next_y + 28],
            radius=4,
            fill=paleta["accent"],
        )

        # Cuerpo
        cuerpo = sl.get("cuerpo", "")
        dibujar_texto_multilinea(
            draw,
            cuerpo,
            f_body,
            max_w,
            pad_x,
            next_y + 55,
            paleta["text_muted"],
            line_spacing=16,
        )

        # Barra de progreso inferior + Swipe indicator
        bar_y = height - 85
        draw.rounded_rectangle([pad_x, bar_y, width - pad_x, bar_y + 8], radius=4, fill=(40, 50, 70, 180))
        prog_w = int((width - 2 * pad_x) * (idx / max(total, 1)))
        draw.rounded_rectangle([pad_x, bar_y, pad_x + prog_w, bar_y + 8], radius=4, fill=paleta["accent"])

        if idx < total:
            swipe_txt = "DESLIZA ➔"
            sbbox = draw.textbbox((0, 0), swipe_txt, font=f_footer)
            draw.text((width - pad_x - (sbbox[2] - sbbox[0]), bar_y - 42), swipe_txt, font=f_footer, fill=paleta["text_main"])

        img_rgb = img_rgba.convert("RGB")
        slide_path = out_dir / f"slide_{idx:02d}.png"
        img_rgb.save(slide_path, "PNG")
        imagenes_pdf.append(img_rgb)

        # =====================================================================
        # Crear Overlay Transparente 9:16 (1080x1920) para el Video de este Slide
        # =====================================================================
        overlay_9_16 = sombreado_9_16.copy()
        odraw = ImageDraw.Draw(overlay_9_16)

        odraw.text((pad_x, 110), autor.upper(), font=f_footer, fill=paleta["text_muted"])
        odraw.text((w_reel - pad_x - (cbbox[2] - cbbox[0]), 110), contador, font=f_footer, fill=paleta["accent"])

        opill_y = 190
        odraw.rounded_rectangle(
            [pad_x, opill_y, pad_x + tw + 44, opill_y + th + 26],
            radius=14,
            fill=(10, 14, 26, 210),
            outline=paleta["accent"],
            width=3,
        )
        odraw.text((pad_x + 22, opill_y + 10), etiqueta, font=f_tag, fill=paleta["accent"])

        onext_y = dibujar_texto_multilinea(
            odraw,
            titulo,
            f_title,
            w_reel - (pad_x * 2),
            pad_x,
            opill_y + th + 55,
            paleta["text_main"],
            line_spacing=18,
        )
        odraw.rounded_rectangle(
            [pad_x, onext_y + 18, pad_x + 140, onext_y + 26],
            radius=4,
            fill=paleta["accent"],
        )
        dibujar_texto_multilinea(
            odraw,
            cuerpo,
            f_body,
            w_reel - (pad_x * 2),
            pad_x,
            onext_y + 50,
            paleta["text_muted"],
            line_spacing=14,
        )

        # Barra de progreso arriba de la zona de subtítulos
        obar_y = h_reel - 220
        odraw.rounded_rectangle([pad_x, obar_y, w_reel - pad_x, obar_y + 8], radius=4, fill=(40, 50, 70, 180))
        odraw.rounded_rectangle([pad_x, obar_y, pad_x + prog_w, obar_y + 8], radius=4, fill=paleta["accent"])

        overlay_path = escenas_dir / f"overlay_slide_{idx:02d}.png"
        overlay_9_16.save(overlay_path, "PNG")

        # Guardar también imagen compuesta 9:16 por si se usa modo estático
        if ia_img_path.exists():
            bg_9_16 = recorte_central(Image.open(ia_img_path).convert("RGB"), w_reel, h_reel).convert("RGBA")
        else:
            bg_9_16 = crear_fondo_moderno(w_reel, h_reel, paleta, seed_offset=idx + 10).convert("RGBA")
        comp_9_16 = Image.alpha_composite(bg_9_16, overlay_9_16).convert("RGB")
        comp_9_16.save(escenas_dir / f"escena_{idx:02d}.png", "PNG")

    if imagenes_pdf:
        pdf_path = out_dir / "carrusel_linkedin.pdf"
        imagenes_pdf[0].save(
            pdf_path,
            "PDF",
            resolution=100.0,
            save_all=True,
            append_images=imagenes_pdf[1:],
        )

    console.print(f"[bold green]✓ Carrusel con fondos IA guardado en:[/bold green] {out_dir}")
    console.print(f"[bold green]✓ Capas 9:16 para videos de cada slide guardadas en:[/bold green] {escenas_dir}")
    return out_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera Carrusel de IG/LinkedIn y capas 9:16.")
    parser.add_argument("--proyecto", type=Path, required=True, help="Carpeta del proyecto")
    parser.add_argument("--tema-color", default="cyber", choices=["cyber", "emerald", "sunset"])
    parser.add_argument("--autor", default="@tu_marca", help="Tu usuario o marca para el encabezado")
    args = parser.parse_args()
    generar_carrusel_proyecto(args.proyecto, args.tema_color, args.autor)
