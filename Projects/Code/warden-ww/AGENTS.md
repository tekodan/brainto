# Repository Guidelines

## Project Structure & Module Organization
This repository is a Magento 2.4.5-p12 Enterprise codebase with Waterworks customizations.
- Core app code: `app/code/` (custom modules under `app/code/Waterworks/*`).
- Frontend theme assets: `app/design/frontend/Waterworks/e2e/` (LESS, JS, images, theme-local `package.json`).
- Magento/public entrypoints: `bin/`, `pub/`, `setup/`, `update/`.
- Automated tests: `dev/tests/` with suites in `unit/`, `integration/`, `api-functional/`, `static/`, `setup-integration/`.
- Deployment helpers: `deploy/` and `bitbucket-pipelines.yml`.

## Build, Test, and Development Commands
- `composer install` installs PHP dependencies (root `composer.json`).
- `php -d memory_limit=-1 bin/magento setup:di:compile` compiles DI proxies/factories.
- `php -d memory_limit=-1 bin/magento setup:static-content:deploy --jobs=4 -f` builds static assets.
- `php bin/magento c:c && php bin/magento c:f` cleans and flushes Magento caches.
- `npm install` (root) installs Magento Grunt tooling dependencies.
- `cd app/design/frontend/Waterworks/e2e && npm install && npm start` runs the theme Gulp pipeline.

## Coding Style & Naming Conventions
- Follow `.editorconfig`: 4 spaces for most files, 2 spaces for YAML/JSON, LF endings.
- PHP style is PSR-2 based (`.php-cs-fixer.dist.php`); prefer short arrays and ordered imports.
- Keep Magento module namespaces PSR-4 compliant (example: `Waterworks\\SalesAssociate\\...` in `app/code/Waterworks/SalesAssociate`).
- Branch/commit naming in history uses ticket IDs, e.g. `WWWEB-6390: Updated collection links` or `fix/WWWEB-6394 ...`.

## Testing Guidelines
- Unit tests: `vendor/bin/phpunit -c dev/tests/unit/phpunit.xml.dist`.
- Integration tests: `vendor/bin/phpunit -c dev/tests/integration/phpunit.xml.dist`.
- Static suite: `vendor/bin/phpunit -c dev/tests/static/phpunit.xml.dist`.
- API functional (GraphQL): `vendor/bin/phpunit -c dev/tests/api-functional/phpunit_graphql.xml.dist`.
- Test classes should use Magento conventions (`*Test.php`), and changed behavior should include or update targeted tests. No explicit repo-wide coverage threshold is enforced.

## Commit & Pull Request Guidelines
- Use concise, imperative commit messages with tracker ID first (`WWWEB-1234: <change>`).
- Keep commits scoped to one concern (code + related tests + required config).
- PRs should include: purpose, impacted modules/paths, deployment/config notes, and validation evidence (commands run, screenshots for UI changes, linked ticket).
- Call out cache/indexer or static deploy requirements when applicable.
