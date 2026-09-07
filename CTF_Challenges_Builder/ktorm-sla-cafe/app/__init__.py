from flask import Flask, g, jsonify, request

from . import botcheck, config, ratelimit, security
from .state import store


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = config.APP_SECRET_KEY

    @app.before_request
    def _load_session():
        token = request.cookies.get(config.SESSION_COOKIE_NAME)
        sid = security.unsign(token) if token else None
        is_new = False
        if sid is None:
            sid = security.new_session_id()
            is_new = True
        g.session_state = store.get_or_create(sid)
        g.session_is_new = is_new

        # Soft automation friction -- see botcheck.py. A matching User-Agent
        # wipes this session's progress; it does not block the request.
        g.is_bot = botcheck.looks_automated_ua(request.headers.get("User-Agent", ""))
        if g.is_bot and not is_new:
            g.session_state.invalidate()

    @app.before_request
    def _throttle_api():
        # Only the JSON API is throttled -- browsing pages is never rate
        # limited. The intended solve makes a handful of /api/* calls per
        # stage; this only bites a runaway retry loop or a script that
        # tries to brute force an endpoint directly instead of solving it.
        if request.path.startswith("/api/"):
            key = g.session_state.session_id
            if not ratelimit.check(key):
                return jsonify({
                    "error": "too many requests, slow down",
                }), 429, {"Retry-After": str(int(ratelimit.WINDOW_SECONDS))}

    @app.after_request
    def _persist_session(response):
        if getattr(g, "session_is_new", False):
            token = security.sign(g.session_state.session_id)
            response.set_cookie(
                config.SESSION_COOKIE_NAME,
                token,
                httponly=True,
                samesite="Lax",
                secure=request.is_secure,
            )
        return response

    @app.context_processor
    def _inject_is_bot():
        return {"is_bot": getattr(g, "is_bot", False)}

    from . import routes
    routes.register(app)

    return app
