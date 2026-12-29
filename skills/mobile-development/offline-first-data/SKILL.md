---
name: offline-first-data
description: "Designs local databases and offline-first behaviour for mobile apps - schema, migrations, transactions, backup and restore, and optional synchronisation. Use when an app stores data on the device, must work without internet, needs a schema migration, or loses or duplicates data."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Offline-first data

The local database is the truth for the screen. The network only updates it. Every feature works in flight mode or clearly says why not.

## Schema
- Primary key: a UUID if the record can leave the device. `created_at`, `updated_at` in UTC; show local time only on screen. A pure calendar date is stored as a date, not as a time stamp.
- Money as an integer in the smallest unit, with its currency. Never add different currencies.
- Let the database enforce rules: `NOT NULL`, `CHECK (qty >= 0)`, `UNIQUE`, foreign keys (SQLite: switch them on per connection, `PRAGMA foreign_keys = ON`).
- Index the columns used to filter and sort the real lists.

## Writing
- Everything that belongs together is one transaction.
- Make user actions repeatable without harm: a unique key per action, so that a double tap or retry does not book twice.
- For quantities, keep a movement log. It allows undo and explains every number.

## Migrations
1. Never edit a published migration; add the next one.
2. Additive first: new column with default, copy data, use it; remove the old one in a later version.
3. Test from **every** version that users can still have, with real-looking data.
4. A failed migration must leave the old database usable. Keep a copy before risky changes.

## Backup and restore
Versioned format, checksum, validation before anything is changed, restore in a transaction or into a new file that replaces the old one. Test damaged, empty, newer and very large files. Encryption: a proven library with authenticated encryption, password through a key derivation function; tell the user that a lost password cannot be recovered.

## Synchronisation, only if needed
Queue of local changes, sent in order with an idempotency key; server version or `updated_at` to detect conflicts; a written rule per data type (last write wins, merge, or ask). Deletions need a marker, otherwise they come back.
