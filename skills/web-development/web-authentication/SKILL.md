---
name: web-authentication
description: "Implements and reviews login, sessions, tokens, password reset, OAuth/OIDC, passkeys, two-factor login and roles for web applications. Use when building or changing sign-in, sign-up, permissions, JWT or social login, or when users are logged out or see data of others."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Web authentication and authorization

Use the framework's or a proven provider's solution. Do not write your own cryptography or token format.

## Choose
| Client | Use |
|---|---|
| server-rendered site or single-page app on the same domain | session cookie: `HttpOnly; Secure; SameSite=Lax`, `__Host-` prefix |
| mobile app or other service | short access token, rotating refresh token |
| login with another account | OpenID Connect, authorization code with PKCE; check `state`, `nonce`, `iss`, `aud` |

Do not store tokens in `localStorage`: any script on the page can read them.

## Password login
- Argon2id or bcrypt; at least 8 characters, long phrases allowed, check against leaked passwords, no forced regular change.
- The same answer and similar time whether the account exists or not, for login, reset and sign-up.
- Limit attempts per account and per address, without letting strangers lock an account for good.
- New session id after login. Password change ends the other sessions.
- Offer passkeys or TOTP; recovery codes are stored hashed.

## Reset and verification links
Random, single use, stored hashed, valid 15-60 minutes, bound to the user, host taken from the configuration and not from the request header.

## JWT
Fixed algorithm, check signature, `exp`, `iss`, `aud`. Minutes, not days. A logout needs a server-side list or refresh-token revocation. The content is readable by everyone.

## Permissions
Checked on the server for every request and record. Roles collect permissions; the code asks for the permission, not the role name. Default is no.

## Tests
Wrong password, expired and reused link, other user's id, role change during a session, CSRF without a token, open redirect in `next=`, logout in a second tab. Log sign-ins and permission changes without passwords or tokens.
