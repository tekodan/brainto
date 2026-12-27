# Resumen ejecutivo de auditoría — 2026-12-27 03:39

**Modo**: --daily · **Hosts**: 14 · **APs WiFi**: 0 · **BT**: 0 · **CVEs correlacionados**: 120

## Severidad de hallazgos

| Severidad | Cantidad |
|---|---|
| CRITICA | 2 |
| ALTA | 0 |
| MEDIA | 9 |
| BAJA | 0 |

**Hosts con hallazgos CRÍTICOS (priorizar YA)**:

- 192.168.1.248 (?)
- 192.168.1.249 (?)

## Top hallazgos priorizados

- **[CRITICA]** 192.168.1.248 — Servicio de base de datos expuesto en red · ATT&CK T1190 / T1552
- **[CRITICA]** 192.168.1.249 — Servicio de base de datos expuesto en red · ATT&CK T1190 / T1552
- **[MEDIA]** 100.66.199.56 — SSH expuesto a internet (sin restricción de origen) · ATT&CK T1133 External Remote Services, T1110 Brute Force (riesgo)
- **[MEDIA]** 192.168.1.106 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle
- **[MEDIA]** 192.168.1.112 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle
- **[MEDIA]** 192.168.1.125 — UPnP/SSDP abierto (facilita mapeo y abuso de NAT) · ATT&CK T1552 / abuso de servicio
- **[MEDIA]** 192.168.1.125 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle
- **[MEDIA]** 192.168.1.226 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle
- **[MEDIA]** 192.168.1.248 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle
- **[MEDIA]** 192.168.1.249 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle
- **[MEDIA]** 192.168.1.250 — Servicio HTTP sin TLS (credenciales en claro) · ATT&CK T1557 Adversary-in-the-Middle

## Contraingeniería — cómo te ve un atacante

Un atacante en la red LAN o con acceso al VPS vería:

- 192.168.1.248: Servicio de base de datos expuesto en red
- 192.168.1.249: Servicio de base de datos expuesto en red
---
*Límite del alcance: análisis y priorización únicamente. Sin explotación ni post-explotación.*
