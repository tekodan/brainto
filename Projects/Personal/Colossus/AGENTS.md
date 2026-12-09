# AGENTS.md — migracion

Single-file documentation repo tracking a WordPress migration from Digital Ocean to Hetzner (Coolify 4.1.0).

## Key facts

- **Server**: Hetzner root@37.27.85.104 (Colossus). SSH key in `~/.ssh/id_ed25519`
- **Platform**: Coolify 4.1.0 at `https://coolify.ronin.com.co`
- **Proxy**: Traefik v3.6 (Docker provider, labels via docker-compose)
- **DB**: PostgreSQL (coolify-db) for Coolify state; MySQL 8.0 (mysql-wp) for WordPress sites
- **Network**: All containers must be on `coolify` bridge network for Traefik and inter-container DNS

## Critical gotchas

- **Never modify Coolify PHP code**. Patch container configs or database directly instead
- **docker_compose_raw** in Coolify's PostgreSQL must be plain-text YAML. `decode(base64)` produces hex-encoded garbage. Use `COPY FROM` + `string_agg(content, chr(10))` instead
- **Reconnecting containers**: `docker compose up -d --force-recreate` strips network connections. Always reconnect with `docker network connect coolify <container>` after recreation
- **ACME rate limits**: HTTP-01 challenge fails behind Cloudflare proxy. Servers fall back to TRAEFIK DEFAULT CERT (self-signed) while Cloudflare in "Full" mode still works
- **Cloudflare DNS**: origin IP must be 37.27.85.104 (not the old DO server). Wildcard `*.ronin.com.co` available

## Useful commands

```bash
# Load local secrets first: source .env

# SSH
ssh "${COLOSSUS_SSH_USER}@${COLOSSUS_HOST}"

# Coolify DB (PostgreSQL)
docker exec -e PGPASSWORD="${COOLIFY_DB_PASSWORD}" coolify-db psql -U coolify -d coolify

# Update docker_compose_raw with file content (safe method)
docker cp /data/coolify/services/<uuid>/docker-compose.yml coolify-db:/tmp/<uuid>.yml
docker exec coolify-db psql -U coolify -d coolify \
  -c "CREATE TEMP TABLE t (c text); COPY t FROM '/tmp/<uuid>.yml'; \
      UPDATE services SET docker_compose_raw = \
      (SELECT string_agg(c, chr(10)) FROM t) WHERE uuid = '<uuid>'; DROP TABLE t;"

# Recreate + reconnect
cd /data/coolify/services/<uuid> && docker compose up -d --force-recreate
docker network connect coolify wp-<project-prefix>

# MySQL (WordPress databases)
docker exec mysql-wp mysql -u root -p"${MYSQL_WP_ROOT_PASSWORD}"

# Traefik logs
docker logs coolify-proxy --tail 50

# Coolify logs
docker logs coolify --tail 50

# Quick site test (bypass Cloudflare)
curl -k -H 'Host: <domain>' https://37.27.85.104/
```

## WordPress migration pattern

1. `UPDATE wp_options/postmeta/posts SET field = REPLACE(field, 'old-domain', 'new-domain')` in MySQL
2. Update `WP_HOME`/`WP_SITEURL` constants in the service's `docker-compose.yml`
3. Add Traefik `Host()` rule with `||` operator for multi-domain routing
4. Recreate container + reconnect to `coolify` network

## Service directory layout

```
/data/coolify/services/<uuid>/
├── docker-compose.yml   # canonical source; Coolify mirrors to docker_compose_raw
└── html/                # WordPress files, bind-mounted to /var/www/html
```

## SSH Recovery (Hetzner Colossus)

- **Disk layout**: `/dev/sda1` (37.9G, `/`), `/dev/sdb` (60G, `/mnt/volume-hel1-2`).
- **Prefer Rescue Mode over web VNC**: Hetzner's browser VNC console (`>_`) often mangles keyboard input and lacks reliable clipboard paste. If `/root/.ssh/authorized_keys` is lost, use **Hetzner Console → Colossus → Rescue → Enable rescue & power cycle (`linux64`)**, then connect ignoring `known_hosts`:
  ```bash
  ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null root@37.27.85.104
  # Add `-i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes` if multiple local keys exist,
  # or `-o PubkeyAuthentication=no` when using the temporary Rescue root password.
  ```
- **Verify live vs. Rescue before mounting**: Run `lsblk` first—if `/dev/sda1` is already mounted on `/`, you are in live Ubuntu (not Rescue) and do not need to mount `/mnt`. Restore `/root/.ssh/authorized_keys` (`chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys`), verify login in a second terminal, and remember to click **Disable rescue** in Hetzner afterward.

## Hosted Site Notes: `odontologospasto.com.co`

- **Stack & deploy**: Astro + Alpine.js site deployed via Coolify (`git push origin HEAD` triggers redeploy).
- **URL conventions**: Service pages must use `/service/...` (not `/servicios/...`), and endodontics must remain `/service/endodoncia-pasto`.
- **Google Ads & conversion tracking**: Direct `gtag.js` (`AW-958530650`, no GTM) in `src/layouts/BaseLayout.astro` fires WhatsApp click conversions with label `UWcgCMXqms0cENqIiMkD` via `gtag('event', 'conversion', ...)`. Consent Mode v2 defaults to `granted`, cookie banner is intentionally removed, and cookie/data policies live at `/politica-de-cookies`. (Campaign activation requires a valid billing method in Google Ads; audience-size yellow warnings do not block.)
- **Colombian healthcare ad compliance**: Footer `LegalBadge.astro`, `/aviso-legal`, and `MedicalBusiness` JSON-LD include RETHUS habilitations (`DHSS0592606` Odontología General, `DHSS0594740` Endodoncia) and restrict `medicalSpecialty` to the 4 advertised specialties (excluding the 6 outsourced ones). Home copy uses "Agenda tu Valoración" (no "valoración gratis" or 3D intraoral scanner claims).
- **Astro + Alpine.js gotcha**: Never leave raw `{i}` or server-only arrays (like `testimonials.length`) inside Alpine directives—use template literal interpolation (e.g. `` `@click={`openFaq = openFaq === ${i} ? null : ${i}`}` ``) or pass server counts via `x-data`.

## Internal Repositories

Seven site repositories live inside this directory (each with its own `AGENTS.md`):

| Repository | Stack | Domain(s) | GitHub Remote | Notes |
|------------|-------|-----------|---------------|-------|
| `estilo-ronin` | Astro 6 + Tailwind v4 + Sitemap | `estilo.ronin.com.co` | `git@github.com:tekodan/estilo-ronin.git` | Migrated from WP (P1) |
| `evolved-earth` | Astro 6 (minimal starter) | — | `git@github.com:tekodan/evolved-earth.git` | Uncustomized Astro scaffold |
| `loesencialesinvisible` | Astro 6 + Tailwind v4 + Sitemap | `loesencialesinvisible.com.co` | `git@github.com:tekodan/loesencialesinvisible.git` | Migrated from WP (P2, 22 posts) |
| `mishell-luna` | Astro 5 + Tailwind v4 (in `mishell/`) | TBD (`danialva.com` placeholder) | `git@github.com:tekodan/mishell-luna.git` | Portfolio/blog for Kimberly Michell Luna Eraso |
| `odontologospasto` | Astro 6 + Tailwind v4 + Alpine.js + Sitemap | `odontologospasto.com.co`, `odontologiamaryllenguevara.com.co` | `git@github.com:tekodan/odontologospasto.git` | Migrated from WP (P5); Coolify auto-deploy, Google Ads `AW-958530650`, RETHUS |
| `odontomaxilofacial` | Astro 6 + Tailwind v4 + Sitemap + Sharp | `odontomaxilofacial.com.co` | `git@github.com:tekodan/odontomaxilofacial.git` | Migrated from WP (P4, 20 pages) |
| `samualvarez` | Astro 5 + Docker/Nginx | — | `git@github.com:tekodan/samualvarez.git` | Portfolio/blog for Ian Samuel Álvarez (*Quiet Bar* template) |
