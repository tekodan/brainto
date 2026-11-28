# Plan de acción — Mantenimiento OPi 5 Pro (2026-11-28)

Revisión de seguridad y performance hecha en vivo por Hermes el 28 nov 2026, 10:30-10:45.

## Estado general

Performance SANO: load 2.3/8 núcleos (CPU 95% idle), RAM 1.4/7.7 GiB usada,
swap 0, NVMe al 34% (297 GB libres), journal 8 MB, /var/log en zram al 21%,
temps 44-45 °C con fan al 100%. Los mayores consumidores de CPU son los
procesos del propio Hermes (gateway + sesiones) y los 3 MCP servers idle.

## Issues encontrados

### Seguridad

- S1 — SSH blando: `PasswordAuthentication` queda en default YES (comentado en
  sshd_config), `PermitRootLogin yes`, escucha en 0.0.0.0:22. Hoy no hubo
  intentos fallidos (solo logins pubkey desde Legion 192.168.1.248), pero si
  algo entra a la LAN puede brute-forcear root con contraseña.
- S2 — fail2ban no instalado.
- S3 — UFW activo (bloquea: se ven [UFW BLOCK] en dmesg) pero las reglas no
  están auditadas (status requiere root). Hay bloques de retorno de Telegram
  (149.154.166.110 → puertos efímeros locales): si xurl/notificaciones se caen,
  revisar que exista allow established/related.
- S4 — Samba (445/139) escucha en 0.0.0.0: superficie en toda la LAN
  (intencional para sync con Legion, pero anotado).
- S5 — 38 paquetes con actualización pendiente: docker-ce, armbian-bsp,
  armbian-firmware, gh, binutils, base-files, entre otros.
- S6 — Docker daemon + containerd corriendo (~130 MB RAM) con jellyfin abajo.

### Performance / funcionamiento

- P1 — jellyfin CAÍDO desde el reboot de hoy 10:00. Se apagó con el sistema a
  las 09:48 (exit 255) y dockerd NO lo re-levantó al arrancar pese a policy
  unless-stopped (journal de docker no muestra intento). Necesita
  `docker start jellyfin` — a menos que se haya parado a mano a propósito.
- P2 — Ventilador 4010 degradado: arranca solo al 90%, gira al 100% siempre
  (ya conocido, candidato a reemplazo).
- P3 — Oops de kernel en cada boot (rockchip_system_monitor → notifier pc=0x0)
  causado por el unbind de pwm-fan que hace opi-fan-control v4. Cosmético
  hoy; reaccionar solo si se vuelve panic.
- P4 — 2 kworkers en D-state persistentes (events_unbound) sin síntomas
  (wa=0, idle 95%). Watch item.
- P5 — Errores RKNPU de región en boot: ruido vendor, rkllama está apagado a
  propósito (NO reactivar).

## Plan de acción

### HOY (5-10 min)

1. Endurecer SSH (bloque único sudo, root sigue entrando con clave desde Legion):

   printf 'PasswordAuthentication no\nPermitRootLogin prohibit-password\n' | sudo tee /etc/ssh/sshd_config.d/99-hardening.conf
   sudo sshd -t && sudo systemctl reload ssh

   Verificar: sshd -t sin errores; abrir otra sesión SSH NUEVA antes de cerrar
   la actual (por si algo quedó mal).

2. Arrancar jellyfin (si no se paró a mano a propósito):

   docker start jellyfin && docker ps

3. Auditar reglas UFW (solo lectura):

   sudo ufw status verbose

   Confirmar: default deny incoming; allow 22 y 445 desde 192.168.1.0/24;
   allow established/related.

### ESTA SEMANA

4. Aplicar las 38 actualizaciones en ventana de calma:

   sudo apt update && sudo apt full-upgrade

   Incluye docker-ce y armbian-bsp. Si trae kernel nuevo → reboot programado.
   (El kernel 6.1.172 del 18-nov ya está corriendo; esto es el resto del pile.)

5. Decidir fail2ban: con SSH keys-only (paso 1) + UFW filtrando por LAN,
   fail2ban pasa a opcional. Si se quiere: sudo apt install fail2ban.

6. Decidir docker: si jellyfin se usa, dejarlo. Si no se va a usar más,
   `sudo systemctl disable --now docker.socket docker.service containerd`
   ahorra ~130 MB y superficie de ataque.

### MÁS ADELANTE / WATCH

7. Reemplazo del ventilador 4010 (recomendado: cualquier 4010/4020 estándar;
   mientras tanto el daemon v4 lo compensa al 100%).
8. Vigilar D-state kworkers: si el load sube con CPU idle → receta en la skill
   opi-server-maintenance (wedge de docker healthcheck).
9. Samba: si se quiere reducir superficie, bind a la interfaz LAN
   (interfaces = enP4p65s0 127.0.0.1 y hosts allow = 192.168.1.).
10. Oops de boot: ignorar salvo que se convierta en panic.

## Contexto de hoy (ya resuelto)

- led-strip.service: crash-loop desde el boot (95+ reinicios) por la uAPI v2
  del kernel vendor que degrada el request GPIO a entrada. Porteado a uAPI v1
  en ~/led_strip.py. Verificado: línea tomada como salida, daemon estable desde
  10:21, la tira enciende a las 17:45 al 40%.
- rkllama.service: inactive/disabled correcto (decisión del 28-nov de no
  reactivarlo).
