"""Modèle Utilisateur avec gestion des rôles."""
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.models import db


def _maintenant() -> datetime:
    """Horodatage UTC timezone-aware (remplace datetime.utcnow déprécié)."""
    return datetime.now(timezone.utc)


class Role:
    VISITOR = "visiteur"
    EDITOR = "editeur"
    ADMIN = "administrateur"

    ALL = (VISITOR, EDITOR, ADMIN)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(80), unique=True, nullable=False, index=True)
    nom = db.Column(db.String(120), nullable=False)
    prenom = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    mot_de_passe_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=Role.VISITOR)
    cree_le = db.Column(db.DateTime, default=_maintenant)

    articles = db.relationship("Article", backref="auteur", lazy=True)

    def definir_mot_de_passe(self, mot_de_passe: str) -> None:
        self.mot_de_passe_hash = generate_password_hash(mot_de_passe)

    def verifier_mot_de_passe(self, mot_de_passe: str) -> bool:
        return check_password_hash(self.mot_de_passe_hash, mot_de_passe)

    @property
    def est_editeur(self) -> bool:
        return self.role in (Role.EDITOR, Role.ADMIN)

    @property
    def est_admin(self) -> bool:
        return self.role == Role.ADMIN

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "login": self.login,
            "nom": self.nom,
            "prenom": self.prenom,
            "email": self.email,
            "role": self.role,
        }

    def __repr__(self) -> str:
        return f"<User {self.login} ({self.role})>"
