# ☁️ Ecosistema de Nube — Dani

## Suscripción principal: Google One / Gemini AI Ultra
- **Gemini AI Ultra**: modelo de IA más potente (uso trabajo Waterworks + personal)
- **YouTube Premium**: sin anuncios + YouTube Music
- **Google Drive**: almacenamiento en la nube (Gemini publica resúmenes diarios aquí)
- **Créditos IA estudio (~$40 USD)**: para herramientas de aprendizaje
- **Otros beneficios** incluidos en el plan

## Dependencia y riesgo
- Alta dependencia de la nube para trabajo y vida familiar
- Si se cae la suscripción o el servicio → impacto en trabajo y familia
- Estrategia de mitigación: Brainto local (Samba) + GitHub como fallback de lectura

## Infraestructura local que respalda
| Componente | Host | Función |
|------------|------|---------|
| Orange Pi 5 Pro (`192.168.1.250`) | Cerebro | Hermes, Brainto, git push oficial |
| Legion (`192.168.1.248`) | Cómputo | Agy, OpenCode, Pi (se apaga ~18:30) |
| Samba brainto | NAS | Segundo Cerebro local (Obsidian) |
| GitHub (`tekodan/brainto`) | Remoto | Réplica de respaldo para lectura |

## Proyectos que dependen de la nube
- Gemini Webcli publica resumen diario a Drive (20:00) → Hermes consolida en Brainto
- Waterworks: Jira/Slack (nube) → Legion/Agy analiza tickets
- danialvarez.co: portafolio web (nube)
