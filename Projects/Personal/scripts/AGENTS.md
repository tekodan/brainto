# AGENTS.md

## Project Overview

Personal collection of standalone Bash utilities and MySQL (`core_config_data`) sanitization scripts used for Waterworks / Mercury (Magento 2 + Warden + AWS EKS/Kubernetes) development and workstation automation.
- **Stack**: Bash (`#!/bin/bash`, `#!/usr/bin/env bash`), MySQL/MariaDB SQL scripts, `kubectl`, `aws` CLI, `jq`, `warden`.
- **No build step or test suite**: Every script is executed directly.

## Directory Structure

```text
scripts/
├── k8s-connect             # Interactive AWS EKS / kubectl pod shell & DB tunnel helper
├── install-k8s-connect.sh  # Installs k8s-connect into /usr/local/bin/k8s-connect
├── reindex_prod_ww.sh      # Flushes Redis DBs (1,2,3,6) & runs on web-prod pods via kubectl
├── winit                   # Clones a repo and writes a Magento 2 Warden .env
├── idb                     # Unpacks latest dump from ~/Descargas & runs warden db import
├── idb.save                # Older backup of idb (contains a syntax typo on gzip line)
├── mdb                     # Updates Magento core_config_data URLs & cookie_domain via Warden
├── hosts                   # Appends 127.0.0.1 <domain> to /etc/hosts via sudo tee
├── mercury.sql             # Full prod→local DB config sanitization for Mercury/Waterworks
├── importdb.sql            # Prod→develop.waterworks.com SQL config rewrite + Algolia prefix
├── inforimportdb.sql       # develop→infordevelop.waterworks.com SQL config rewrite
├── algolia.sql             # Prod→develop.waterworks.com + Elasticsearch/2FA SQL rewrite
├── startup                 # Launches desktop apps & VirtualBox Windows10 VM via nohup
└── files/                  # Empty scratch folder
```

## Developer Commands

```bash
# Syntax-check any bash script before running or committing
bash -n k8s-connect
bash -n install-k8s-connect.sh
bash -n reindex_prod_ww.sh

# Install k8s-connect to /usr/local/bin
./install-k8s-connect.sh
```

## Config & Environment

- `k8s-connect` honors `DB_HOST` (default `db.prod.mercury.waterworks.com`) and `DB_PORT` (default `3306`), and uses the active AWS CLI profile/region (`aws configure get region`, fallback `us-east-1`).
- **`k8s-connect` DB tunnel architecture**: Because the Waterworks database migrated to AWS RDS (replacing the old in-cluster `db-tunnel` pod), `create_tunnel()` spins up an **ephemeral `alpine/socat` pod** in the selected namespace (listening on `13306` → `${DB_HOST}:${DB_PORT}`), runs `kubectl port-forward` to it, and cleans up the pod on exit/kill/recreate.
- `idb` assumes Spanish locale downloads folder `$HOME/Descargas`.
- `winit` writes `.env` inside the newly cloned project directory (with empty `BLACKFIRE_*_TOKEN` placeholders).

## Gotchas

- **Production impact (`reindex_prod_ww.sh`, `k8s-connect`)**: Never execute `reindex_prod_ww.sh` or run `k8s-connect` blindly—always check `kubectl config current-context` first.
- **`k8s-connect` install & stale tunnels**: Editing `k8s-connect` in this repo does not update the global command until you run `./install-k8s-connect.sh` (or `sudo cp k8s-connect /usr/local/bin/k8s-connect && sudo chmod +x /usr/local/bin/k8s-connect`). Do not port-forward to `waterworks-mercury-prod-be-*` pods (they only run nginx/php-fpm), and ignore the legacy endpoint-less `db-tunnel-svc` in `magento-prod`. If a previous tunnel hangs, kill lingering `kubectl port-forward` processes and delete any leftover ephemeral socat pod.
- **Known typos in legacy files**:
  - `algolia.sql` and `importdb.sql` have a malformed trailing `path` string (`waterworks_mulesoft_queue/waterworks_mulesoft_rest/hostUPDATE core_config_data`)—verify before running against a DB.
  - `idb.save` has an unclosed quote on `gzip -d` and is kept only as a legacy backup; edit `idb` instead.
- **Ignored runtime artifacts**: `nohup.out` and `*.swp` are excluded in `.gitignore`.
- **Never hardcode credentials**: Keep AWS/DB/Blackfire secrets out of these scripts.
