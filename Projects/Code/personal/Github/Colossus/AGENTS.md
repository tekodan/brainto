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
# SSH
ssh root@37.27.85.104

# Coolify DB (PostgreSQL)
docker exec -e PGPASSWORD="Aps702taSQaqCxr5ThrigavQvRIWPTAfX4Jyh2kX9bU=" coolify-db psql -U coolify -d coolify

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
docker exec mysql-wp mysql -u root -p'MysqlWpSecure2026!'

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
