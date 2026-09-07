# NOSJ - CTF Challenge Analysis & Findings

## Overview
- **Challenge Name**: NOSJ (Insane - Web by SAFCSP / Flagyard)
- **Target URL**: `http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com`
- **Stack**: Python (Flask), JSON Schema (`jsonschema`), Session Cookies (`itsdangerous` HMAC-SHA1).

## Discovered Endpoints & Behavior

| Endpoint | Method | Input Format | Behavior / Response |
|---|---|---|---|
| `/` | `GET` | HTML | Home page with Buyer/Seller links |
| `/register/buyer` | `POST` | `application/json` (`username`, `password`) | Registers buyer account (`200 OK`) |
| `/login/buyer` | `POST` | `application/json` (`username`, `password`) | Logs in buyer, returns Flask session `{'role':'buyer', 'user': '...'}` and presents `/buyer/invite` form |
| `/buyer/invite` | `POST` | `application/json` (`invitation`) | Expects valid invitation code (`400 Invalid invitation code`) |
| `/register/seller` | `POST` | `application/json` (`username`, `password`, `bio`, `activated`) | Strict `jsonschema` check: `activated` must be boolean. If `true` -> `403 You cannot set 'activated' to true.` If `false` -> `200 Seller registration completed.` |
| `/login/seller` | `POST` | `application/json` (`username`, `password`) | Logs in seller. Unactivated sellers return `403 Login failed. Seller account is not activated.` |
| `/seller/dashboard` | `GET` | Cookie Session (`role: seller`) | Requires active seller session (`302 -> ../`) |

## Key Security Mechanics Observed
1. **JSON Schema Enforcement on Seller Register**:
   - Requires `username` (string), `password` (string), `bio` (string), `activated` (boolean).
   - Rejects non-boolean types for `activated` with `400 JSON validation error: ... is not of type 'boolean'`.
   - Explicitly blocks setting `activated: true` on registration.

2. **Session Cookie Structure**:
   - `session`: `eyJyb2xlIjoiYnV5ZXIiLCJ1c2VyIjoiLi4uIn0.apkwIw.signature`
   - Payload: `{"role": "buyer", "user": "..."}`.
