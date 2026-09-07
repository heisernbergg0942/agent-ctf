import secrets

from flask import Flask, g, jsonify, render_template, request

from . import auth, config, movies, ratelimit


def _get_bearer_token():
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        return header[len("Bearer "):].strip()
    return None


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = config.APP_SECRET_KEY

    @app.before_request
    def _throttle():
        if request.path.startswith("/api/") or "openid-connect" in request.path:
            key = request.remote_addr or "unknown"
            if not ratelimit.check(key):
                return jsonify({"error": "too many requests, slow down"}), 429

    # ---------------------------------------------------------------- pages
    @app.get("/")
    def index():
        return render_template("index.html", movies=movies.MOVIES, vip=movies.VIP_SCREENING)

    @app.get("/login")
    def login_page():
        return render_template("login.html", realm=config.REALM)

    # ---------------------------------------------------- Keycloak-shaped IdP endpoints
    @app.get(f"/realms/{config.REALM}/protocol/openid-connect/certs")
    def jwks():
        return jsonify(config.jwks())

    @app.post(f"/realms/{config.REALM}/protocol/openid-connect/token")
    def token_endpoint():
        # Direct Access Grant (Resource Owner Password Credentials), a real
        # Keycloak client feature -- mirrored here for flavor/discoverability.
        username = request.form.get("username") or (request.get_json(silent=True) or {}).get("username")
        password = request.form.get("password") or (request.get_json(silent=True) or {}).get("password")
        if username == config.DEMO_USERNAME and password == config.DEMO_PASSWORD:
            token = auth.issue_token(username, role="user")
            return jsonify({"access_token": token, "token_type": "Bearer", "expires_in": 3600})
        return jsonify({"error": "invalid_grant"}), 401

    # -------------------------------------------------------------- app API
    @app.post("/api/login")
    def api_login():
        data = request.get_json(silent=True) or {}
        username = str(data.get("username", ""))
        password = str(data.get("password", ""))
        if username == config.DEMO_USERNAME and password == config.DEMO_PASSWORD:
            token = auth.issue_token(username, role="user")
            return jsonify({"success": True, "access_token": token})
        return jsonify({"success": False, "error": "Invalid username or password."}), 401

    @app.get("/api/movies")
    def api_movies():
        return jsonify({"movies": movies.MOVIES})

    def _require_token():
        token = _get_bearer_token()
        if not token:
            return None, (jsonify({"error": "missing bearer token"}), 401)
        try:
            claims = auth.verify_token(token)
        except auth.TokenError as exc:
            return None, (jsonify({"error": f"invalid token: {exc}"}), 401)
        return claims, None

    @app.get("/api/me")
    def api_me():
        claims, err = _require_token()
        if err:
            return err
        return jsonify({"claims": claims})

    @app.post("/api/buy-ticket")
    def api_buy_ticket():
        claims, err = _require_token()
        if err:
            return err
        data = request.get_json(silent=True) or {}
        movie_id = data.get("movie_id")
        movie = next((m for m in movies.MOVIES if m["id"] == movie_id), None)
        if not movie:
            return jsonify({"error": "unknown movie"}), 404
        seat = f"{chr(65 + secrets.randbelow(8))}{1 + secrets.randbelow(20)}"
        return jsonify({
            "success": True,
            "confirmation": f"Ticket confirmed for {claims.get('preferred_username')}: "
                             f"'{movie['title']}' @ {movie['showtime']}, seat {seat}.",
        })

    @app.get("/api/vip-screening")
    def api_vip_screening():
        claims, err = _require_token()
        if err:
            return err
        if claims.get("role") not in ("vip", "admin"):
            return jsonify({"error": "This screening is for VIP members only."}), 403
        return jsonify({
            "success": True,
            "screening": movies.VIP_SCREENING,
            "flag": config.FLAG,
        })

    return app
