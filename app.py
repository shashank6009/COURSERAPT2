from flask import Flask, request, jsonify, session, redirect, url_for, Response
from src.security_utils import sanitize_input, escape_html, is_valid_email
from src import db
from src.auth import create_user, authenticate_user, authorize_user


app = Flask(__name__)
app.config["SECRET_KEY"] = "safevault-dev-secret-change-in-production"


@app.route("/")
def index() -> Response:
    return redirect(url_for("static_form"))


@app.route("/webform", methods=["GET"])
def static_form() -> Response:
    return app.send_static_file("webform.html")


@app.route("/register", methods=["POST"]) 
def register():
    username = request.form.get("username") or (request.json or {}).get("username")
    email = request.form.get("email") or (request.json or {}).get("email")
    password = request.form.get("password") or (request.json or {}).get("password")

    try:
        if not username or not email or not password:
            return jsonify({"error": "Missing fields"}), 400
        if not is_valid_email(email):
            return jsonify({"error": "Invalid email"}), 400
        user_id = create_user(username, email, password)
        return jsonify({"message": "User registered", "user_id": user_id}), 201
    except Exception as ex:
        return jsonify({"error": str(ex)}), 400


@app.route("/login", methods=["POST"]) 
def login():
    username = request.form.get("username") or (request.json or {}).get("username")
    password = request.form.get("password") or (request.json or {}).get("password")
    if not username or not password:
        return jsonify({"error": "Missing credentials"}), 400
    ok = authenticate_user(username, password)
    if not ok:
        return jsonify({"error": "Invalid username or password"}), 401
    session["username"] = sanitize_input(username)
    session["role"] = authorize_user(session["username"]) or "user"
    return jsonify({"message": "Logged in", "role": session["role"]})


@app.route("/submit", methods=["POST"]) 
def submit():
    if "username" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.form.get("data") or (request.json or {}).get("data")
    if data is None:
        return jsonify({"error": "Missing data"}), 400
    safe_input = sanitize_input(data)
    safe_echo = escape_html(safe_input)
    return jsonify({"received": safe_echo})


@app.route("/admin", methods=["GET"]) 
def admin():
    if "username" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    role = session.get("role")
    if role != "admin":
        return jsonify({"error": "Forbidden"}), 403
    return jsonify({"message": "Welcome, admin"})


def _ensure_static_mapping():
    # Serve webform.html as a static asset without enabling directory listing
    import os
    static_folder = os.path.dirname(__file__)
    app.static_folder = static_folder
    app.add_url_rule("/webform.html", endpoint="static_file_webform", build_only=True)


if __name__ == "__main__":
    _ensure_static_mapping()
    # Initialize DB before serving
    db.initialize_database()
    app.run(host="127.0.0.1", port=5000, debug=False)


