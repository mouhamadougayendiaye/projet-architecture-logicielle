"""Décorateurs de contrôle d'accès basé sur les rôles."""
from functools import wraps

from flask import abort
from flask_login import current_user


def role_requis(*roles):
    """Restreint l'accès à une liste de rôles donnés."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator
