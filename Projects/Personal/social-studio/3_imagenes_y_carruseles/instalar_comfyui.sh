#!/usr/bin/env bash
# =============================================================================
# Instalador Automatizado de ComfyUI + Soporte GGUF (para RTX 4060 8GB VRAM)
# =============================================================================
set -e

COMFY_DIR="$HOME/social-studio/3_imagenes_y_carruseles/ComfyUI"

echo "🚀 Instalando ComfyUI optimizado para tu RTX 4060 (8GB VRAM) + 64GB RAM..."

if [ ! -d "$COMFY_DIR" ]; then
    git clone https://github.com/comfyanonymous/ComfyUI.git "$COMFY_DIR"
fi

cd "$COMFY_DIR"
uv venv .venv --python 3.11
uv pip install --python .venv/bin/python torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu124
uv pip install --python .venv/bin/python -r requirements.txt

# Instalar nodo ComfyUI-GGUF para poder correr FLUX.1-dev/schnell Q4_K_S y Wan2.1 en 8GB VRAM
mkdir -p "$COMFY_DIR/custom_nodes"
if [ ! -d "$COMFY_DIR/custom_nodes/ComfyUI-GGUF" ]; then
    git clone https://github.com/city96/ComfyUI-GGUF.git "$COMFY_DIR/custom_nodes/ComfyUI-GGUF"
    uv pip install --python .venv/bin/python -r "$COMFY_DIR/custom_nodes/ComfyUI-GGUF/requirements.txt"
fi

echo ""
echo "✅ ComfyUI + ComfyUI-GGUF instalados en: $COMFY_DIR"
echo ""
echo "📥 ¿Qué modelo descargar según tu necesidad?"
echo "  Opción 1 (Rápido, 1 archivo de 6.5 GB - SDXL Lightning 4-steps):"
echo "    wget -c -O \"$COMFY_DIR/models/checkpoints/juggernautXL_lightning.safetensors\" \\"
echo "      \"https://huggingface.co/RunDiffusion/Juggernaut-XL-Lightning/resolve/main/Juggernaut_RunDiffusionPhoto2_Lightning_4Steps.safetensors\""
echo ""
echo "  Para encender el servidor de ComfyUI:"
echo "    cd \"$COMFY_DIR\" && ./.venv/bin/python main.py --lowvram"
