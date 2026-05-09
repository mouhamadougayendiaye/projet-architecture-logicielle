"""Modèle Catégorie."""
from app.models import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))

    articles = db.relationship("Article", backref="categorie", lazy=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nom": self.nom,
            "description": self.description,
        }

    def __repr__(self) -> str:
        return f"<Category {self.nom}>"
