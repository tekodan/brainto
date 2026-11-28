#!/usr/bin/env python3
"""
Módulo 3A: Motor Local de Video e Imagen con IA en tu RTX 4060 (8GB VRAM).
Usa PyTorch CUDA + AnimateDiff-Lightning (4-step) + epiCRealism (fp16) para generar
para CADA SLIDE del carrusel:
  1. Un clip de video real generado por IA (`escenas_ia/video_ia_01.mp4` ... `video_ia_06.mp4`)
     con personas, objetos, iluminación cinemática y movimiento fluido.
  2. La fotografía fotorrealista de ese slide (`escenas_ia/escena_01.png` ... `escena_06.png`)
     para usar como fondo del carrusel estático (PNG/PDF).
"""
import argparse
import gc
import json
import subprocess
from pathlib import Path
import requests
import torch
from diffusers import AnimateDiffPipeline, EulerDiscreteScheduler, MotionAdapter
from huggingface_hub import hf_hub_download
from PIL import Image
from rich.console import Console
from rich.panel import Panel
from safetensors.torch import load_file

console = Console()


def asegurar_vram_libre():
    """Descarga cualquier modelo de Ollama que haya quedado en VRAM antes de usar la GPU."""
    try:
        r = requests.get("http://localhost:11434/api/ps", timeout=3)
        if r.status_code == 200:
            for m in r.json().get("models", []):
                nombre = m.get("name")
                if nombre:
                    subprocess.run(["ollama", "stop", nombre], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def exportar_boomerang_mp4(frames: list[Image.Image], salida_mp4: Path, fps: int = 12):
    """
    Convierte los fotogramas IA en un clip MP4 en bucle boomerang (ida y vuelta suave)
    para que pueda repetirse durante toda la narración del slide sin saltos bruscos.
    """
    tmp_frames_dir = salida_mp4.parent / f".tmp_{salida_mp4.stem}"
    tmp_frames_dir.mkdir(parents=True, exist_ok=True)

    secuencia = list(frames) + list(reversed(frames[1:-1]))
    for idx, frame in enumerate(secuencia):
        frame.save(tmp_frames_dir / f"f_{idx:03d}.png", "PNG")

    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        str(tmp_frames_dir / "f_%03d.png"),
        "-vf",
        "scale=1080:1920:flags=lanczos,minterpolate=fps=24:mi_mode=blend,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "19",
        str(salida_mp4),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    for f in tmp_frames_dir.glob("*.png"):
        f.unlink(missing_ok=True)
    tmp_frames_dir.rmdir()


def generar_fondos_ia(carpeta_proyecto: Path, pasos: int = 4) -> bool:
    if not torch.cuda.is_available():
        console.print("[yellow]⚠️ CUDA no disponible, se usarán fondos gráficos.[/yellow]")
        return False

    asegurar_vram_libre()

    json_path = carpeta_proyecto / "pack_contenido.json"
    pack = json.loads(json_path.read_text(encoding="utf-8"))
    slides = pack.get("carrusel", [])
    escenas = pack.get("escenas_reel", [])

    prompts = []
    for idx, sl in enumerate(slides, 1):
        p = sl.get("prompt_visual_en", "").strip()
        if not p and idx <= len(escenas):
            p = escenas[idx - 1].get("prompt_visual_en", "").strip()
        if not p:
            p = "cinematic shot of modern technology workspace, glowing lights, moody atmosphere, 8k photorealistic"
        prompts.append((idx, p))

    out_dir = carpeta_proyecto / "escenas_ia"
    out_dir.mkdir(parents=True, exist_ok=True)

    console.print(
        Panel(
            f"[bold cyan]🎥 Generando {len(prompts)} Videos + Fotos IA Reales en tu RTX 4060[/bold cyan]\n"
            "Motor: [yellow]AnimateDiff-Lightning (4-step) + epiCRealism (fp16 + Smart Offload)[/yellow]"
        )
    )

    dtype = torch.float16

    adapter = MotionAdapter().to(dtype=dtype)
    ckpt_path = hf_hub_download("ByteDance/AnimateDiff-Lightning", f"animatediff_lightning_{pasos}step_diffusers.safetensors")
    adapter.load_state_dict(load_file(ckpt_path, device="cpu"))

    pipe = AnimateDiffPipeline.from_pretrained(
        "emilianJR/epiCRealism",
        motion_adapter=adapter,
        torch_dtype=dtype,
    )

    pipe.scheduler = EulerDiscreteScheduler.from_config(
        pipe.scheduler.config,
        timestep_spacing="trailing",
        beta_schedule="linear",
    )
    pipe.vae.enable_slicing()
    pipe.vae.enable_tiling()
    # Aprovecha tus 64GB de RAM para que la RTX 4060 jamás se quede sin VRAM
    pipe.enable_model_cpu_offload()

    negative_prompt = (
        "text, watermark, letters, typography, blurry, low quality, deformed, disfigured, ugly, cartoon, anime"
    )

    for idx, prompt_en in prompts:
        full_prompt = f"cinematic film still, photorealistic, ultra detailed, dramatic lighting, shallow depth of field, {prompt_en}"
        generator = torch.Generator(device="cpu").manual_seed(1000 + idx * 37)

        output = pipe(
            prompt=full_prompt,
            negative_prompt=negative_prompt,
            num_frames=16,
            width=448,
            height=768,
            guidance_scale=1.0,
            num_inference_steps=pasos,
            generator=generator,
        )
        frames = output.frames[0]

        mid_frame = frames[len(frames) // 2].resize((1080, 1920), Image.Resampling.LANCZOS)
        img_path = out_dir / f"escena_{idx:02d}.png"
        mid_frame.save(img_path, "PNG")

        vid_path = out_dir / f"video_ia_{idx:02d}.mp4"
        exportar_boomerang_mp4(frames, vid_path, fps=10)

        console.print(f"  ✓ Slide {idx:02d}: Video IA ([green]{vid_path.name}[/green]) + Foto IA ([cyan]{img_path.name}[/cyan])")

    del pipe
    del adapter
    gc.collect()
    torch.cuda.empty_cache()

    console.print(f"[bold green]✓ Todos los fondos de Video e Imagen IA generados en:[/bold green] {out_dir}")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera Videos e Imágenes IA reales para cada slide en tu RTX 4060.")
    parser.add_argument("--proyecto", type=Path, required=True)
    args = parser.parse_args()
    generar_fondos_ia(args.proyecto)
