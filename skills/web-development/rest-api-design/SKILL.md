---
name: rest-api-design
description: "Designs, documents and reviews REST APIs - resources, status codes, errors, pagination, versioning, idempotency and webhooks. Use when creating or changing HTTP endpoints, writing an OpenAPI file, or integrating with another API."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# REST API design

## Contract first
Write method, path, request, response and errors (OpenAPI if the project uses it) and agree before coding.

- Nouns in plural: `GET /orders/{id}/items`. At most two levels deep.
- `GET` never changes anything; `PUT` and `DELETE` can be repeated safely.

| Status | Meaning |
|---|---|
| 200, 201 + `Location`, 202, 204 | done, created, accepted for later, done without content |
| 400, 422 | unreadable request, invalid values |
| 401, 403, 404 | not logged in, not allowed, does not exist (also use it to hide foreign records) |
| 409, 412 | conflict with the current state |
| 429 + `Retry-After`, 503 | too many requests, temporarily unavailable |

## Errors
One format everywhere, for example RFC 9457:
```json
{"type": "https://example.com/errors/validation", "title": "Invalid input", "status": 422, "errors": {"email": ["is required"]}}
```
A stable machine-readable code, a readable text, a request id. No stack trace or SQL.

## Lists
Always limited, with a maximum. Cursor paging for large or changing lists. Allow-list for filter and sort fields.

## Reliable writing
- `Idempotency-Key` for payments and orders: store key and response, return the same response again.
- `ETag` with `If-Match`, or a version field, against lost updates.
- Times in ISO 8601 with offset, money as a string or smallest unit plus currency, ids as strings if they can exceed 2^53.

## Change without breaking
New optional fields are allowed. Removing, renaming or changing a meaning needs a new version and an announced end of the old one.

## Webhooks and foreign APIs
Verify the signature on the raw body, reject old time stamps, answer quickly and work in a queue, expect duplicates and wrong order. For outgoing calls: timeout, limited retries with growing random delay, only when repeating is safe. Tests use recorded answers, not the live service.

Test each endpoint: success, invalid, no login, foreign record, repeated request.
