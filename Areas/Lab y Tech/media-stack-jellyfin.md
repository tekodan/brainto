# Documentación del Sistema Multimedia y Automatización (Media Stack)

**Fecha de creación:** 6 de diciembre de 2026
**Ubicación:** Orange Pi 5 Pro (`/home/coraje/media-stack`)
**Objetivo:** Automatización de descarga de películas y series, gestión de indexadores y reproducción centralizada mediante Jellyfin.

---

## 1. Arquitectura de Contenedores y Puertos

El stack multimedia corre mediante Docker Compose en modo red `network_mode: host` para evitar bloqueos del firewall (UFW) y problemas de resolución UDP con los trackers BitTorrent.

| Servicio | Puerto Principal | URL de Acceso Local | Función Principal |
| :--- | :--- | :--- | :--- |
| **Jellyfin** | `8096` | `http://192.168.1.250:8096` | Servidor de streaming y reproducción multimedia. |
| **Radarr** | `7878` | `http://192.168.1.250:7878` | Gestión, seguimiento y solicitud automatizada de películas. |
| **Prowlarr** | `9696` | `http://192.168.1.250:9696` | Gestor y sincronizador de indexadores (trackers de torrents). |
| **qBittorrent** | `8081` | `http://192.168.1.250:8081` | Cliente de descargas BitTorrent (Cred: `admin` / `LIQCs3rDU`). |

---

## 2. Estructura de Volúmenes y Rutas

Las rutas de almacenamiento están montadas de forma unificada bajo `/srv/media` en el servidor:
- **Películas (Destino final):** `/srv/media/peliculas` (Mapeado en Radarr y Jellyfin como `/media/peliculas`).
- **Descargas (Temporales/Activas):** `/srv/media/descargas` (Mapeado en qBittorrent como `/media/descargas`).
- **Límites de red qBittorrent:** Subida limitada a 12.5 MB/s (100 Mbps) para no saturar la conexión; descarga ilimitada. Puerto de pares abierto en UFW: `6881` (TCP/UDP).

---

## 3. Escena de Trackers y Contenido en Español / Latino

### Limitación de Trackers Públicos Globales
Los indexadores públicos predeterminados en Prowlarr (como YTS, The Pirate Bay, LimeTorrents) están enfocados en contenido en inglés. Encontrar versiones en **español latino** de alta calidad (WEB-DL / BluRay) de forma automática es complejo debido a:
1. Escasez de ripeadores activos en latino en redes abiertas BitTorrent.
2. Predominio de versiones CAM o Telesync de baja calidad.

### Fuentes Principales de Referencia en Español (Latino y Castellano)
- **Cinecalidad:** Portal líder enfocado casi en su totalidad en cine en español latino de alta calidad.
- **DescargasDD:** El foro de referencia absoluto en el mundo hispano con secciones separadas para Castellano y Español Latino.
- **DonTorrent / EliteTorrent / MejorTorrent:** Plataformas generalistas en español (su sujeta a constantes cambios de dominio por bloqueos de operadoras).

---

## 4. Estrategias y Automatizaciones Futuras

1. **Perfiles de Calidad y Formatos Personalizados en Radarr:**
   - Uso de formatos personalizados con expresiones regulares para priorizar lanzamientos etiquetados como `Dual`, `Latino`, `Castellano` o `Español`:
     `(?i)(dual|latino|castellano|español|espanol)`
2. **Scraping automatizado con Playwright:**
   - Alternativa avanzada para saltar protecciones anti-bot (Cloudflare) en portales como Cinecalidad mediante scripts de Python con Playwright para extracción automatizada de enlaces magnet hacia qBittorrent.
