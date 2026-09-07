# OVERCLOCK / YamalBio

## Category
Web (Final Round)

## Summary
A two-service web challenge: a PHP login page (Overclock Cyber Café) on port 8080 acting as a reverse proxy, and a FastAPI/GraphQL backend (YamalBio) on port 8000. The PHP front-end is a red herring. The real vulnerability chain involves:

1. **Service discovery** — Port 8000 exposes the FastAPI backend directly
2. **IDOR** — `/api/users/{id}` lacks authorization checks, leaking privileged users' `sign_key`
3. **JWT forgery** — The leaked `sign_key` is used as the HS256 JWT secret
4. **GraphQL mutation** — `submitBio` + `commitBio` triggers unsafe YAML deserialization
5. **Arbitrary file read** — YAML payload uses `builtins.open` to read `/F L A G .md`

## Steps

### 1. Reconnaissance
- Port scan reveals port 8000 running `uvicorn` (Python ASGI server)
- `/openapi.json` exposes the full REST + GraphQL API schema
- Endpoints: `/api/signup`, `/api/login`, `/api/users/{id}`, `/graphql`

### 2. IDOR on User Endpoint
- Register and login to obtain a valid JWT containing `user_id`, `name`, `sign_key`
- `GET /api/users/{id}` accepts any authenticated user's token to read any user
- Users 1 (`scout_1`) and 2 (`scout_2`) have `can_edit_yaml_bio: true` and expose their `sign_key`

### 3. JWT Forgery
- Each user's JWT is HS256-signed with their `sign_key` (MD5 hash) as the secret
- Forge a JWT for `scout_1` using the leaked `sign_key`

### 4. GraphQL YAML Deserialization
- Scout users can call `submitBio` and `commitBio` GraphQL mutations
- `commitBio` deserializes the submitted YAML using Python's unsafe `yaml.load()`
- Craft a YAML payload using `builtins.open` to read files:

```yaml
flag1: !<tag:yaml.org,2002:python/object/apply:builtins.next> [!<tag:yaml.org,2002:python/object/apply:builtins.open> ["/F L A G .md"]]
```

### 5. Flag Extraction
- After committing the YAML payload, query `playerBio { personalInfo }` to read the deserialized file content
- The flag appears in the `flag1` field

## Reproduce
```bash
python3 FirstRound/Web/Chall/Overclock/solve.py --target http://54.151.159.120:8000
```

## Vulnerabilities Exploited
- **IDOR (CWE-639)**: `/api/users/{user_id}` lacks per-user authorization
- **JWT Secret Exposure (CWE-798)**: `sign_key` used as JWT secret is exposed in API responses
- **Insecure Deserialization (CWE-502)**: Unsafe `yaml.load()` via GraphQL `commitBio` mutation
- **Exposed Internal Service**: Port 8000 directly accessible without authentication

## Flag
MPTC{Y_que_fue_no_hiciste_na}
