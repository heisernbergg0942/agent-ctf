import base64
import functools

from flask import Response, g, jsonify, redirect, render_template, request, url_for

from . import config, decoys, totp_util, webauthn_util
from .state import Credential, store


def _b64url_decode(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)


def _b64url_encode(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def require_stage(minimum, *, api=False, redirect_to="index"):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            if g.session_state.stage < minimum:
                if api:
                    return jsonify({"error": "stage not unlocked"}), 403
                return redirect(url_for(redirect_to))
            return fn(*args, **kwargs)
        return wrapper
    return deco


def register(app):

    # ---------------------------------------------------------------- pages
    @app.get("/")
    def index():
        return render_template("index.html", stage=g.session_state.stage)

    @app.get("/login")
    def login_page():
        return render_template(
            "login.html",
            pw_hash=config.EMPLOYEE_PASSWORD_SHA256,
            username=config.EMPLOYEE_USERNAME,
        )

    @app.get("/totp")
    @require_stage(config.STAGE_LOGGED_IN, redirect_to="login_page")
    def totp_page():
        return render_template("totp.html")

    @app.get("/passkey/register")
    @require_stage(config.STAGE_TOTP_OK, redirect_to="totp_page")
    def passkey_register_page():
        return render_template(
            "passkey_register.html",
            username=g.session_state.username or config.EMPLOYEE_USERNAME,
            decoy_devices=decoys.DECOY_DEVICE_NAMES,
        )

    @app.get("/passkey/auth")
    @require_stage(config.STAGE_TOTP_OK, redirect_to="totp_page")
    def passkey_auth_page():
        return render_template("passkey_auth.html")

    @app.get("/manager")
    def manager_page():
        return render_template(
            "manager.html",
            stage=g.session_state.stage,
            username=g.session_state.username,
            is_manager=g.session_state.stage >= config.STAGE_MANAGER,
        )

    # -------------------------------------------------------- decoy routes
    @app.get("/api/menu")
    def menu():
        return jsonify({
            "menu": [
                {"item": "Angkor Iced Coffee", "price": "$2.50"},
                {"item": "Kampot Pepper Latte", "price": "$3.25"},
                {"item": "Palm Sugar Cold Brew", "price": "$3.00"},
            ]
        })

    @app.get("/kitchen/notes")
    def kitchen_notes():
        return jsonify({"note": decoys.DECOY_TRIVIA, "node": decoys.DECOY_NODE})

    @app.get("/api/status")
    def status():
        return jsonify({"status": "ok", "build": decoys.DECOY_BUILD})

    # -------------------------------------- client-side automation beacon
    @app.post("/api/client-check")
    def client_check():
        # Fired by base.html when navigator.webdriver is true -- catches
        # Selenium/Playwright/Puppeteer-driven browsers whose User-Agent
        # otherwise looks ordinary. Same soft penalty as the server-side
        # User-Agent check in botcheck.py.
        data = request.get_json(silent=True) or {}
        if data.get("webdriver") is True:
            g.session_state.invalidate()
            return jsonify({"ok": True, "reset": True})
        return jsonify({"ok": True, "reset": False})

    @app.get("/static/js/oracle-debug.js")
    def oracle_debug_js():
        lines = [
            f'const ORACLE_KEY = "{config.ORACLE_KEY}";',
            "",
            "async function verifyWithDebugOracle(code) {",
            "  const res = await fetch('/api/something-you-have-verify?debug=1', {",
            "    method: 'POST',",
            "    headers: {'Content-Type': 'application/json'},",
            "    body: JSON.stringify({code})",
            "  });",
            "  return res.json();",
            "}",
        ]
        return Response("\n".join(lines) + "\n", mimetype="application/javascript")

    # ---------------------------------------------------- Stage 1: login
    @app.post("/api/login")
    def api_login():
        data = request.get_json(silent=True) or {}
        username = str(data.get("username", ""))
        password = str(data.get("password", ""))

        if username == config.EMPLOYEE_USERNAME and password == config.EMPLOYEE_PASSWORD:
            g.session_state.username = config.EMPLOYEE_USERNAME
            g.session_state.stage = max(g.session_state.stage, config.STAGE_LOGGED_IN)
            return jsonify({"success": True, "next": url_for("totp_page")})

        return jsonify({"success": False, "error": "invalid credentials"}), 401

    # ------------------------------------------------ Stage 2: TOTP oracle
    @app.post("/api/something-you-have-verify")
    @require_stage(config.STAGE_LOGGED_IN, api=True)
    def api_totp_verify():
        data = request.get_json(silent=True) or {}
        code = str(data.get("code", "")).strip()
        debug_mode = request.args.get("debug") is not None

        if code and totp_util.is_valid(code):
            g.session_state.stage = max(g.session_state.stage, config.STAGE_TOTP_OK)
            return jsonify({"success": True, "next": url_for("passkey_register_page")})

        body = {"success": False, "error": "invalid code"}
        if debug_mode:
            leak = totp_util.oracle_hmac(totp_util.current_code())
            body["debug"] = decoys.debug_envelope("hmac_leak", leak)
        return jsonify(body), 200

    # -------------------------------------------------- Stage 3: WebAuthn
    @app.post("/api/webauthn/register/options")
    @require_stage(config.STAGE_TOTP_OK, api=True)
    def webauthn_register_options():
        username = g.session_state.username or config.EMPLOYEE_USERNAME
        existing = [c.attested for c in store.credentials_for(username)]
        options, state = webauthn_util.register_begin(username, existing)
        g.session_state.webauthn_reg_state = state
        return jsonify(dict(options))

    @app.post("/api/webauthn/register/verify")
    @require_stage(config.STAGE_TOTP_OK, api=True)
    def webauthn_register_verify():
        state = g.session_state.webauthn_reg_state
        g.session_state.webauthn_reg_state = None  # one-time, consumed regardless of outcome
        if state is None:
            return jsonify({"success": False, "error": "no pending registration"}), 400

        data = request.get_json(silent=True) or {}
        try:
            auth_data = webauthn_util.register_complete(state, data)
        except Exception as exc:  # noqa: BLE001 -- surfaced to the player as a plain error
            return jsonify({"success": False, "error": f"verification failed: {exc}"}), 400

        username = g.session_state.username or config.EMPLOYEE_USERNAME
        handle = config.webauthn_user_handle(username)
        cred = Credential(
            attested=auth_data.credential_data,
            sign_count=auth_data.counter,
            owner_username=username,
            owner_handle=handle,
            nickname=f"{username}'s passkey",
        )
        store.add_credential(cred)
        g.session_state.stage = max(g.session_state.stage, config.STAGE_PASSKEY_READY)
        return jsonify({"success": True, "credentialId": _b64url_encode(cred.credential_id)})

    @app.post("/api/webauthn/auth/options")
    @require_stage(config.STAGE_TOTP_OK, api=True)
    def webauthn_auth_options():
        username = g.session_state.username or config.EMPLOYEE_USERNAME
        creds = [c.attested for c in store.credentials_for(username)]
        if not creds:
            return jsonify({"error": "no passkey registered yet"}), 400
        options, state = webauthn_util.authenticate_begin(creds)
        g.session_state.webauthn_auth_state = state
        return jsonify(dict(options))

    @app.post("/api/webauthn/auth/verify")
    @require_stage(config.STAGE_TOTP_OK, api=True)
    def webauthn_auth_verify():
        state = g.session_state.webauthn_auth_state
        g.session_state.webauthn_auth_state = None  # one-time, consumed regardless of outcome
        if state is None:
            return jsonify({"success": False, "error": "no pending assertion"}), 400

        data = request.get_json(silent=True) or {}
        all_creds = [c.attested for c in store.all_credentials()]
        try:
            matched, response = webauthn_util.authenticate_complete(state, all_creds, data)
        except Exception as exc:  # noqa: BLE001
            return jsonify({"success": False, "error": f"verification failed: {exc}"}), 400

        # --- INTENTIONAL FLAW -----------------------------------------
        # The credential ID, challenge, origin, RP ID, authenticator data
        # and signature were just verified correctly by python-fido2 above
        # (`matched` is the AttestedCredentialData that produced a valid
        # signature over this exact challenge). What we do NOT do is check
        # that the client-supplied userHandle actually belongs to the
        # owner of `matched`. We trust it blindly instead.
        submitted_handle = response.response.user_handle
        # -----------------------------------------------------------------

        record = store.get_credential(matched.credential_id)
        if record is None:
            return jsonify({"success": False, "error": "unknown credential"}), 400

        if submitted_handle == config.MANAGER_USER_HANDLE:
            g.session_state.username = config.MANAGER_USERNAME
            g.session_state.stage = config.STAGE_MANAGER
            return jsonify({
                "success": True,
                "identity": config.MANAGER_USERNAME,
                "next": url_for("manager_page"),
            })

        g.session_state.stage = max(g.session_state.stage, config.STAGE_PASSKEY_READY)
        return jsonify({
            "success": True,
            "identity": record.owner_username,
            "next": url_for("manager_page"),
        })

    # -------------------------------------------------------------- flag
    @app.get("/flag")
    @require_stage(config.STAGE_MANAGER, api=True)
    def flag():
        return jsonify({"flag": config.FLAG})
