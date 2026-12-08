# AGENTS.md — Waterworks Mercury (Magento 2 EE)

## Project Overview

- **Platform**: Magento 2 Enterprise Edition 2.4.7-p2 (`magento/project-enterprise-edition`)
- **Codename**: Mercury — Waterworks e-commerce backend
- **Architecture**: Magento backend + NestJS microservices behind a Cosmo Router (GraphQL Gateway)
- **PHP version**: 8.2 (pinned in composer.json platform)
- **Mode**: `developer` (see `app/etc/env.php` → `MAGE_MODE`)

## Key Commands

```bash
# Standard Magento CLI (bin/magento is copied from vendor by composer post-install)
bin/magento <command>

# DI compilation (requires increased memory)
php -d memory_limit=-1 bin/magento setup:di:compile

# Static content deploy (force, 4 jobs)
php -d memory_limit=-1 bin/magento setup:static-content:deploy --jobs=4 -f

# Install dependencies (composer patches applied automatically via cweagans/composer-patches)
composer install

# Enable a custom module
bin/magento module:enable Waterworks_<ModuleName>
bin/magento setup:upgrade
bin/magento cache:flush

# PHP-CS-Fixer (config at .php-cs-fixer.dist.php)
vendor/bin/php-cs-fixer fix

# PHPStan
vendor/bin/phpstan analyse
```

## Architecture

### Custom Modules (62 modules under `app/code/Waterworks/`)

Key modules:
| Module | Purpose |
|--------|---------|
| `Waterworks_Framework` | Core shared utilities, serializer |
| `Waterworks_Mercury` | Mercury microservices integration |
| `Waterworks_MercuryApi` | REST API for Mycel microservices to persist product data |
| `Waterworks_MercuryStatus` | Admin dashboard for microservice health monitoring |
| `Waterworks_GraphQlSchemaCache` | GraphQL schema caching |
| `Waterworks_MulesoftQueue` | Mulesoft integration queue management |
| `Waterworks_Burro` | Order sync to Mulesoft |
| `Waterworks_PerformanceProfiler` | GraphQL mutation profiler (activate via `X-Profile: true` header) |
| `Waterworks_Redis` | Custom Redis cache backend with `keys()` and `delete()` passthrough |
| `Waterworks_Catalog` | Catalog customizations |
| `Waterworks_Checkout` | Checkout customizations |
| `Waterworks_Company` | B2B company features |
| `Waterworks_ConfigurableProduct` | Configurable product logic |
| `Waterworks_Inventory` | Inventory management |
| `Waterworks_Shipping` | Shipping integrations |
| `Waterworks_SlackLogger` | Slack logging (`bin/magento slack:test`) |
| `Waterworks_Tools` | CLI tools (archive orders, customer reports, MySQL JSON) |

### Other Custom Code
- `app/code/Avalara/` — Avalara AvaTax integration
- `app/code/GoDataFeed/` — DataFeedWatch feed management
- `app/design/frontend/Waterworks/legacy/` — Legacy theme (parent: `Magento/luma`)

### Consumer App (`consumer/`)
Separate PHP application for RabbitMQ message consumers. Has its own `composer.json` and dependencies (`php-amqplib/php-amqplib`, `adhocore/cli`). Installed during Docker build. Not part of the main Magento autoload.

### Microservices
Magento communicates with NestJS microservices via GraphQL Gateway (Cosmo Router). Services include: products, customers, checkout, cart, orders, prices, cache, locations, cms-content, project-folder, magento-auth, url-rewrites, m3 (ERP sync).

## CI/CD (Bitbucket Pipelines)

### Branch → Deploy Mapping
| Branch | Deploy Target |
|--------|--------------|
| `main` | dev → staging (manual) → prod (manual), with Cosmo reload + cache flush |
| `develop` | dev → staging (manual) |
| `fr` | FR environment |
| `infor` | Infor environment |
| `DSO-*` | dev (manual trigger) |
| Tags `*.*.*` | dev auto-deploy |

### Pipeline Steps (in order)
1. `builddb` — Connect to RDS, restore stripped DB dump if empty
2. `build_composer` — `composer install`, copy `deploy/env.php.build` → `app/etc/env.php`
3. `setup:di:compile` — DI compilation
4. `setup:static-content:deploy` — Static assets, then sync to S3 (`static.waterworks.com`)
5. `docker_build_tag_push` — Build Docker image, push to ECR
6. `deploy` — Trigger K8s deploy via `magento-mercury-pipelines` repo
7. `cosmo_reload` — Regenerate Cosmo Router config
8. `flush_cache` — Flush Redis + Cloudflare

### Docker
- Base image: `863480458793.dkr.ecr.us-east-2.amazonaws.com/magento-mercury-backend:latest`
- Entrypoint: `deploy/entrypoint.sh`
- Installs `n98-magerun2` and consumer CLI deps at build time

## Directory Map

| Path | Purpose |
|------|---------|
| `app/code/Waterworks/` | 62 custom modules |
| `app/etc/config.php` | Module enable/disable registry |
| `app/etc/env.php` | Runtime config (generated at build, gitignored) |
| `deploy/` | Deployment scripts, entrypoint, env.php.build template |
| `deploy/scripts/` | Config scripts (algolia, avalara, braintree, fedex, smtp, etc.) |
| `patches/` | Composer patches for Magento core and third-party modules |
| `consumer/` | Separate RabbitMQ consumer application |
| `generated/` | Auto-generated DI code (gitignored, rebuilt on compile) |
| `var/` | Runtime var (logs, cache, sessions — gitignored) |
| `pub/static/` | Deployed static assets (gitignored, served from S3 in prod) |

## Important Conventions & Gotchas

1. **`bin/magento` is not committed** — It's copied from `vendor/magento/magento2-base/bin/magento` by composer post-install/update scripts. If missing, run `composer install`.

2. **`app/etc/env.php` is generated at build time** from `deploy/env.php.build` via `envsubst`. It's gitignored. For local dev, you may need to create it manually or copy from the build template.

3. **Static assets are served from S3/CloudFront** in production (`static.waterworks.com`), not from `pub/static/`. The `deploy_statics` step syncs to S3 after `setup:static-content:deploy`.

4. **Composer patches** are applied automatically via `cweagans/composer-patches`. Patch definitions are in `composer.json` → `extra.patches`. Patches fix idempotent data patches, area code issues, and GraphQL schema cache bugs.

5. **DI compile needs `memory_limit=-1`** — Magento's DI compilation is memory-intensive. Always use `php -d memory_limit=-1 bin/magento setup:di:compile`.

6. **Redis cache backend** — Custom `Waterworks\Redis\Cache\Backend\Redis` extends Magento's Redis backend, adding `keys()` and `delete()` passthrough to the raw Redis client. Cache uses Redis DB 2 (default) and DB 3 (page_cache).

7. **RabbitMQ via CloudAMQP** — Queue connection is to CloudAMQP (`crisp-orange-poodle.rmq6.cloudamqp.com`), not local RabbitMQ.

8. **Elasticsearch** — Host: `mercury-elastic`, port 9200, index prefix: `magento2`.

9. **Performance Profiler** — Activate by sending `X-Profile: true` HTTP header with GraphQL requests. Returns timing data in `profiling` field of GraphQL response. Zero overhead when not activated.

10. **GraphQlSchemaCache** — Custom module caches GraphQL schema to avoid regeneration on every request.

11. **MAGE_MODE = developer** — Code is compiled on-the-fly in developer mode. In production, `setup:di:compile` is required.

12. **Document root is `pub/`** — `directories.document_root_is_pub = true`.

13. **⚠️ Magento override chain — NEVER assume a class does only what you see in its source code.** Magento modifies native behaviors through three mechanisms that can completely alter execution flow:

- **Plugins (Interceptors)** — Defined in `di.xml` with `<type><plugin>`. Can wrap (`around`), precede (`before`) or succeed (`after`) any public method. Search all `di.xml`: `grep -r '<plugin' app/code/ vendor/`.
- **Preferences** — Defined in `di.xml` with `<preference>`. Completely replace a class or interface. If there's `<preference for="FooInterface" type="BarClass"/>`, then `BarClass` is what's actually instantiated.
- **Observers** — Defined in `events.xml`. Fire on system events and can silently modify flow. Search with `grep -r '<observer' app/code/ vendor/`.

**Golden rule**: When analyzing a class and something "doesn't add up" or a hypothesis isn't confirmed, **always** search for plugins, preferences and observers that alter the behavior. Use `bin/magento dev:di:info <ClassName>` to see the full interceptor chain.

14. **Magento 2.4.x Staging Schema — `row_id` ≠ `entity_id`** — Magento EE con staging duplica los IDs de producto. `catalog_product_entity` tiene ambas columnas con valores distintos. Las tablas EAV de valores (`_varchar`, `_int`, `_decimal`, `_text`) referencian `row_id`, NO `entity_id`.

    Tablas de relación producto:
    | Tabla | Columna padre | Columna hijo |
    |-------|--------------|--------------|
    | `catalog_product_super_link` | `parent_id` = **row_id** del padre | `product_id` = **entity_id** del hijo |
    | `catalog_product_super_attribute` | `product_id` = **row_id** del configurable | — |

    Join correcto para variantes de un configurable:
    ```sql
    SELECT parent.sku, child.sku
    FROM catalog_product_super_link cpsl
    JOIN catalog_product_entity parent ON cpsl.parent_id = parent.row_id
    JOIN catalog_product_entity child  ON cpsl.product_id = child.entity_id
    WHERE parent.sku = 'SKU';
    ```

## Testing

- **PHPUnit**: `vendor/bin/phpunit` (standard Magento test framework)
- **PHPStan**: `vendor/bin/phpstan analyse` (level configured in phpstan config)
- **MFTF**: `vendor/bin/mftf` (Magento Functional Testing Framework)
- **PHP-CS-Fixer**: `vendor/bin/php-cs-fixer fix` (PSR2 + short arrays, one-space concat)
- **PHP_CodeSniffer**: `vendor/bin/phpcs` (Magento coding standard)

Test files excluded from classmap: `**/dev/**`, `**/Test/**` (see composer.json autoload).

## Third-Party Extensions

| Package | Purpose |
|---------|---------|
| `algolia/algoliasearch-magento-2` | Algolia search |
| `avalara/avatax-magento` | Avalara tax calculation |
| `amasty/module-seo-toolkit-*` | Amasty SEO toolkit |
| `amasty/gdpr-cookie` | GDPR cookie consent |
| `mageplaza/layered-navigation-m2` | Layered navigation |
| `mageplaza/module-smtp` | SMTP email |
| `mailchimp/mc-magento2` | Mailchimp integration |
| `datafeedwatch/dfwconnector-magento2` | DataFeedWatch product feeds |
| `wolfsellers/module-enabledisabletfa` | TFA toggle
