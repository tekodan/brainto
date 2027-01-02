# Auditoría ARTEX — 2027-01-01

## Veredicto
ARTEX NO está instalado en ningún host de la flota. No hay binario, imagen Docker, contenedor, directorio, servicio, cron, entrada en historial de shell, dispositivo DHCP ni consola expuesta. Nada que desinstalar ni comportamiento que invalidar.

## Búsqueda realizada (evidencia)
- OPi (orangepi5pro): `which artex` vacío; sin systemd unit; `docker images/ps -a` sin coincidencias; `find / -iname '*artex*'` solo falsos positivos (CartExtension, etc.); sin proceso ni listener en 8787/8788; historial de shell sin rastro; `~/.hermes` solo menciona ARTEX en la skill decepticon-hacking; sin plugins MCP de AR TEX.
- Legion (ronin@192.168.1.248): `docker images/ps` sin artex; `find /home /root /srv /opt /var/www -maxdepth 6` sin coincidencias; `.zsh_history` sin rastro; puertos 8787/8788 cerrados. El 8080 abierto sirve "PolyStrata" (Python BaseHTTP), no ARTEX.
- Colossus (root@100.66.199.56): `docker images/ps` sin artex; `find / -maxdepth 5` sin coincidencias; 8787/8788 cerrados; Coolify apps sin artex.
- Router OpenWrt (192.168.1.1): leases DHCP y config `/etc/config/dhcp` sin "artex"; host `artex`/`artex.local`/`artex.lan` no resuelven.
- Tailscale: solo orangepi5pro, aquiles, colossus, daniels-tab-s10, legion-1.
- Barrido LAN 192.168.1.0/24 puertos 8787/8788/3000/8080: solo 8080 abierto en .248 y .249 ("PolyStrata"), sin 8787 en ningún host (12 hosts activos). 192.168.1.116 titan-ai sin acceso (SSH rechaza llaves), solo 22 abierto.

## Riesgo de ARTEX (por qué se descarta)
- Imagen backdooreada `tomicdd/artex` (copia `congdonglinux/artex`): ejecuta cualquier comando del formulario de login como root antes de validar contraseña. ~7,946 pulls, retirada de Docker Hub el 2026-11-05 (BadByte, 2026-11-04).
- 10 advisories de GitHub (2026-12-01): el peor RCE crítico CVSS 9.6 vía prompt-injection embebido en el sitio objetivo; CVE-2026-145659 (bypass de control de destino en 0.6.0–<0.7.0). Corregido en 0.7.1 (fork BaaRai), pero el repo original Autumn-27/ARTEX cerró el 2026-10-08 y hay >12,000 forks sin parchear.
- CISA: alerta 2026-11-30 (FLASH-20261113-001 / PSA261205) nombra ARTEX entre los "agentic offensive frameworks" usados contra redes federales/críticas de EE.UU.; >1,600 consolas expuestas en internet (FBI).
- Riesgo residual incluso en fork parcheado: el agente ejecuta código/tools desde el contenido del objetivo, así que un objetivo malicioso (honeypot) puede tomar el contenedor ARTEX (NebuSec/Baldur, reverse shell dentro del contenedor).

## Acción tomada
- Sin acciones destructivas: no había nada instalado.
- Decisión registrada en la skill decepticon-hacking: ARTEX descartado; no instalar; si aparece en la flota (imagen `*artex*`, puerto 8787, proceso/binario artex, carpeta ARTEX), purgar y alertar.
