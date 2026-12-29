---
name: mysql-database-design
description: "Designs MySQL schemas, writes and optimises SQL, chooses indexes and plans migrations without downtime or data loss. Use when creating tables, when a query is slow, for EXPLAIN output, index decisions, or a risky schema change."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# MySQL design and optimisation

## Design
- Start from the questions the application asks, then normalise. Duplicate data only for a measured reason, and name who keeps it correct.
- Types: `BIGINT UNSIGNED` keys, `DECIMAL` for money, `DATETIME` in UTC, `utf8mb4`, `NOT NULL` unless "unknown" has a meaning.
- Let the database enforce rules: foreign keys, `UNIQUE`, `CHECK`.
- Multi-tenant: the tenant id is the first column of keys and indexes, and composite foreign keys keep a child in the same tenant.

## Slow query
1. Get the real query with real parameters and its time (slow query log).
2. `EXPLAIN ANALYZE`. Look for full scans on large tables, rows examined far above rows returned, `filesort` and temporary tables.
3. Fix in this order: remove the query or N+1 → select fewer rows and columns → rewrite → index → cache.

**Index**: equality columns first, then the range or sort column; add selected columns only for a very frequent query. `(a, b)` already covers `(a)`. Each index slows down writes; look for unused ones in `sys.schema_unused_indexes`.

**Prevents index use**: function on the column (`DATE(created_at) = ...` → range), leading `%`, different type or collation, `OR` over different columns (→ `UNION ALL`).

**Paging**: large `OFFSET` is slow. Use `WHERE id < last_id ORDER BY id DESC LIMIT 50`.

## Changing a live table
1. Tested backup, size of the table, expected lock. `ALGORITHM=INSTANT` or `INPLACE, LOCK=NONE` fails instead of locking silently; large tables: gh-ost or pt-online-schema-change.
2. Expand → deploy code that works with both → fill in small batches → switch → remove the old column in a later release.
3. Write the way back before you start.
4. Read-only first: `SELECT COUNT(*)` with the same `WHERE` before `UPDATE` or `DELETE`.

Ask before running anything that changes production data. Test with a realistic amount of data: 100 rows prove nothing.
