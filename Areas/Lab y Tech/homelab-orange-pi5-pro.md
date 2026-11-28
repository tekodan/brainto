# 🖧 Proyecto: Homelab en Orange Pi 5 Pro (8GB LPDDR5)

> Estado: ⏳ **Esperando hardware** (no ha llegado). Spec listo para ejecutar.
> Creado: 2026-10-28

## 1. Hardware Architecture & Boundaries

- **Target Device:** Orange Pi 5 Pro (Rockchip RK3588S, 8-Core ARM64)
- **RAM:** 8GB LPDDR5
- **Boot & Primary Storage:** SSD NVMe M.2 2280 (ext4, mounted at `/mnt/storage`)
- **Base OS:** Armbian Minimal (Debian/Ubuntu Server) — headless (sin escritorio)
- **Networking:** 1x Gigabit Ethernet (static DHCP assigned by OpenWrt router at 192.168.1.10)
- **Cooling:** Active cooling (4010 5V fan) + custom PETG enclosure (¡imprimir en la Prusa! 🖨️)

## 2. Workload & Service Allocation

1. **Network Storage (NAS):**
   - Samba server / NFS sharing `/mnt/storage/nas`
   - Filebrowser / lightweight UI for mobile/web file access
2. **Media Center:**
   - Jellyfin container con aceleración por hardware via Rockchip VPU (RKMPP)
   - Pass-through devices: `/dev/dri`, `/dev/dma_heap`, `/dev/rga`, `/dev/mpp_service`
   - Transcoding cache en NVMe (`/mnt/storage/cache`), NO en `/dev/shm`
3. **Task Multiplexer & Agent Daemon:**
   - Herdr (herdr-core) como servicio systemd nativo para sesiones persistentes
4. **Local LLM Engine:**
   - Ollama ARM64 binary
   - Modelo: `gemma4:e2b` (quantized 4-bit, ~2.3GB RAM con KV cache)
   - CPU: 4 threads (OLLAMA_NUM_PARALLEL=1) pinned a núcleos Cortex-A76
   - Keep-alive: 5 minutos de idle eviction

## 3. Execution Plan

### Phase 1: System Baseline & Memory Hardening
- [ ] Verify kernel version and ARM64 architecture (`uname -m`)
- [ ] Check NVMe mount points and permissions under `/mnt/storage`
- [ ] Configure zRAM (50% RAM, zstd/lz4):
  ```bash
  sudo apt update && sudo apt install -y zram-tools
  # /etc/default/zramswap → PERCENT=50, ALGO=zstd
  sudo systemctl restart zramswap
  ```

### Phase 2: Storage & NAS (propuesto)
- [ ] Samba: compartir `/mnt/storage/nas` (usuario/contraseña, red local)
- [ ] Filebrowser en Docker o binario (puerto dedicado)
- [ ] Estructura de carpetas: `/nas/{media,docs,backups,projects}`
- [ ] Snapshots/backup básico (rsync programado)

### Phase 3: Jellyfin + RKMPP (propuesto)
- [ ] Docker Compose con devices passthrough (`/dev/dri`, `/dev/dma_heap`, `/dev/rga`, `/dev/mpp_service`)
- [ ] Cache de transcodificación en `/mnt/storage/cache`
- [ ] Verificar transcodificación H.264/H.265 → prueba real con 1 stream 4K
- [ ] Biblioteca de medios apuntando a `/nas/media`

### Phase 4: Ollama + gemma4:e2b (propuesto)
- [ ] Instalar Ollama binario ARM64
- [ ] Variables: `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_KEEP_ALIVE=5m`, `OLLAMA_NUM_THREADS=4`
- [ ] Pull `gemma4:e2b` (4-bit) y benchmark de tokens/s
- [ ] Exponer API local para Hermes

### Phase 5: Hermes (Herdr) como daemon
- [ ] Instalar herdr-core como servicio systemd
- [ ] Sesiones persistentes + watchdog
- [ ] Conectar con el Ollama local (o modelos cloud según tarea)

## 📝 Notas técnicas de Dani (verificar al llegar)

1. **Kernel = clave para RKMPP.** Usar kernel BSP/vendor de Armbian (6.1 rockchip-rk3588), NO mainline puro — el transcoding por hardware de Jellyfin depende de los drivers MPP/RGA del BSP.
2. **NVMe 2280 vs 2242:** verificar el largo físico que acepta la Pro (el 2280 puede quedar colgado si el slot es 2242 → posible extender/soporte impreso en PETG).
3. **Docker Compose** para Jellyfin + Filebrowser (actualizaciones limpias); Ollama y Hermes como systemd nativo.
4. **Ollama solo CPU** en RK3588 (GPU/Mali aún experimental) — por eso 4 threads en A76 y expectativas realistas: ~5-10 tok/s.
5. **zRAM zstd al 50%** ✅ buena decisión con solo 8GB.
6. **Case PETG** → primer gran print funcional de la Prusa + contenido para el post de impresora 3D con electrónicos 📸

## 🔗 Relacionado
- Tareas: Orange Pi 5 comprada (#90), SSD NVMe (#91)
- Post impresora 3D con electrónicos (#95) — el case PETG cuenta como material
- Prusa MK3S: imprimir el case + ventilación (4010 fan mounts)
