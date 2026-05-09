"""Fabrique de l'application Flask (pattern Application Factory)."""
from flask import Flask
from flask_login import LoginManager

from config import Config
from app.models import db
from app.models.user import User


login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
login_manager.login_message_category = "warning"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def create_app(config_class=Config):
    """Construit et retourne une instance configurée de l'application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    # Enregistrement des blueprints (séparation par responsabilité)
    from app.views.public import public_bp
    from app.views.auth import auth_bp
    from app.views.editor import editor_bp
    from app.views.admin import admin_bp
    from app.api.rest import rest_bp
    from app.api.soap import soap_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(editor_bp, url_prefix="/editor")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(rest_bp, url_prefix="/api")
    app.register_blueprint(soap_bp, url_prefix="/soap")

    return app
