from flask import Flask

def create_app():
    app = Flask(__name__)

    # REQUIRED
    app.secret_key = "supersecretkey123"

    # CRITICAL FOR HUGGING FACE (cookies via proxy/HTTPS)
    app.config["SESSION_COOKIE_SECURE"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "None"
    app.config["SESSION_COOKIE_HTTPONLY"] = True

    # (Optional but helps in some cases)
    app.config["SESSION_COOKIE_DOMAIN"] = None

    from .routes import main
    app.register_blueprint(main)

    return app