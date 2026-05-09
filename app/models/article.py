"""Modèle Article."""
from app.models import db
from app.models.user import _maintenant


class Article(db.Model):
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    contenu = db.Column(db.Text, nullable=False)
    cree_le = db.Column(db.DateTime, default=_maintenant, index=True)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "titre": self.titre,
            "description": self.description,
            "contenu": self.contenu,
            "cree_le": self.cree_le.isoformat() if self.cree_le else None,
            "categorie": self.categorie.nom if self.categorie else None,
            "auteur": self.auteur.login if self.auteur else None,
        }

    def __repr__(self) -> str:
        return f"<Article {self.titre[:30]}>"
