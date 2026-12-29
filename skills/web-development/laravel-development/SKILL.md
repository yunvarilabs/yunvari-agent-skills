---
name: laravel-development
description: "Builds and reviews PHP and Laravel applications - routes, validation, Eloquent, authorization, queues, migrations, configuration and tests. Use when working in a Laravel project or writing modern PHP, or when a Laravel page is slow, insecure or untested."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Laravel and PHP development

## First
Read `composer.json` (versions), `routes/`, one complete existing feature and the project's own rules. Follow its structure, even if you would choose another. Use `php artisan route:list` and `php artisan about` for facts.

## Request path
Route → middleware → Form Request (validation **and** `authorize`) → thin controller → business class → model.

- Use `$request->validated()`, never `$request->all()`, for writing. Explicit `$fillable`.
- Authorise the record, not only the login: policy or a query limited to the owner, `$user->orders()->findOrFail($id)`.
- In multi-tenant systems, take the tenant from the session or token, never from the request, and test access with a second tenant.
- Blade: `{{ }}`. `{!! !!}` only for sanitised content.

## Eloquent
- `with()` for relations used in loops. During development: `Model::preventLazyLoading(! app()->isProduction())`.
- Aggregate in SQL (`withCount`, `withSum`), not in collections. Large data: `chunkById` or `lazyById`.
- Several writes: `DB::transaction`. Concurrent changes: `lockForUpdate` or a unique index, not check-then-insert.
- Raw SQL only with bindings.

## Queues and schedule
Jobs can run twice: make them idempotent. Set `tries`, `backoff`, `timeout`; dispatch with `afterCommit`. Pass ids, not whole objects. Watch `failed_jobs`. Restart workers after deployment.

## Configuration
`env()` only in `config/`; elsewhere `config()`, otherwise it is null after `config:cache`. `APP_DEBUG=false` in production. Never change `APP_KEY` when encrypted data exists.

## PHP
`declare(strict_types=1)` if the project uses it, typed properties and return types, enums, `readonly`, `match`. Exceptions instead of `false`. Money as integers or decimals, not floats.

## Finish
```
vendor/bin/pint --test
php artisan test
```
Feature tests per endpoint: success, invalid, guest, wrong owner. Never run tests or `migrate:fresh` against a database with real data; check the connection first.
