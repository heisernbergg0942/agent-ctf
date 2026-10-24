---
name: ctf-web-json-patch-idor
description: Use when a JSON Patch endpoint lacks authorization.
---
# JSON Patch (RFC 6902) IDOR -> privilege escalation

Proven on: FlagYard OhMyPatch ("Butcher" portal, Flask + flask-jwt-extended).

## When
A route named ``/patch`` (or any "update" route) answers **PATCH** and applies
an RFC 6902 JSON Patch document to a resource, with no authorization check.

## Attack (self-promote to admin)
1. Register a normal account; the API may leak required fields one at a time
   ("Missing field: name/age/department") — just supply each and keep POSTing.
   You get a JWT (id = ``sub``).
2. GET the collection (e.g. ``/users``) and map your user id to its **list
   index** — JSON-pointer paths are INDEX-based, and index != id (e.g. id 5 is
   usually index 4).
3. PATCH ``/patch`` with a JSON Patch list:
   ```json
   [{"op":"replace","path":"/users/<MY_INDEX>/role","value":"admin"}]
   ```
   The patch persists (confirm with a fresh collection GET).
4. Access the admin-gated resource (e.g. ``/flag``) -> flag.

## Mechanics & pitfalls
- The body MUST be an RFC 6902 list of ``{op, path, value}`` objects; a bare
  JSON object returns ``Invalid JSON data``. ``op`` = ``replace``/``add``/
  ``test`` etc.
- The route is often 405 on GET/POST/PUT and only accepts PATCH.
- ``/role`` at the top level may only patch an in-memory echo; the real win is
  the per-resource path ``/users/<idx>/role``.
- If the pointer indexes an array out of range you get ``Invalid JSON data``;
  enumerate the collection first to get the exact index.
