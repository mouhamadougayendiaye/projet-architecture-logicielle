"""Modèle Jeton d'authentification pour l'accès aux services web restreints."""
import secrets

from app.models import db
from app.models.user import _maintenant


class Token(db.Model):
    __tablename__ = "tokens"

    id = db.Column(db.Integer, primary_key=True)
    valeur = db.Column(db.String(64), unique=True, nullable=False, index=True)
    description = db.Column(db.String(255))
    cree_le = db.Column(db.DateTime, default=_maintenant)
    actif = db.Column(db.Boolean, default=True, nullable=False)

    @staticmethod
    def generer_valeur() -> str:
        return secrets.token_urlsafe(32)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "valeur": self.valeur,
            "description": self.description,
            "cree_le": self.cree_le.isoformat() if self.cree_le else None,
            "actif": self.actif,
        }

    def __repr__(self) -> str:
        return f"<Token {self.valeur[:8]}...>"
