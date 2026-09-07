from flask import Flask, jsonify, render_template, request

from . import config, ratelimit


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
        return render_template("index.html", questions=config.QUESTIONS)

    @app.post("/api/verify")
    def verify():
        data = request.get_json(silent=True) or {}
        results = {}
        all_correct = True
        for q in config.QUESTIONS:
            submitted = str(data.get(q["id"], ""))
            ok = config.check_answer(q["id"], submitted)
            results[q["id"]] = ok
            if not ok:
                all_correct = False

        response = {"results": results, "success": all_correct}
        if all_correct:
            response["flag"] = config.FLAG
        return jsonify(response)

    return app
