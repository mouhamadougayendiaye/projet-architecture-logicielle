"""Service Jeton : génération et validation des tokens d'accès aux services web."""
from typing import Optional

from app.models import db
from app.models.token import Token


class TokenService:
    @staticmethod
    def lister():
        return Token.query.order_by(Token.cree_le.desc()).all()

    @staticmethod
    def generer(description: str = "") -> Token:
        token = Token(valeur=Token.generer_valeur(), description=description.strip())
        db.session.add(token)
        db.session.commit()
        return token

    @staticmethod
    def supprimer(token_id: int) -> bool:
        token = Token.query.get(token_id)
        if not token:
            return False
        db.session.delete(token)
        db.session.commit()
        return True

    @staticmethod
    def est_valide(valeur: Optional[str]) -> bool:
        if not valeur:
            return False
        token = Token.query.filter_by(valeur=valeur, actif=True).first()
        return token is not None
