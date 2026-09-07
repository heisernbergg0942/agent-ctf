from flask import Flask, jsonify, render_template, request

from . import config, nosql, ratelimit


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = config.APP_SECRET_KEY

    @app.before_request
    def _throttle():
        if request.path.startswith("/api/"):
            key = request.remote_addr or "unknown"
            if not ratelimit.check(key):
                return jsonify({"error": "too many requests, slow down"}), 429

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/login")
    def api_login():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "expected a JSON body"}), 400

        username = data.get("username")
        password = data.get("password")
        if username is None or password is None:
            return jsonify({"error": "username and password required"}), 400

        user = nosql.find_one(config.USERS, {"username": username, "password": password})
        if user is None:
            return jsonify({"error": "invalid credentials"}), 401

        if user["role"] == "admin":
            return jsonify({
                "success": True,
                "role": user["role"],
                "message": f"Welcome, {user['username']}.",
                "flag": config.FLAG,
            })

        return jsonify({
            "success": True,
            "role": user["role"],
            "message": f"Welcome, {user['username']}. (Not an admin account -- nothing interesting here.)",
        })

    return app
