"""Service Catégorie."""
from typing import Optional

from app.models import db
from app.models.category import Category


class CategoryService:
    @staticmethod
    def lister():
        return Category.query.order_by(Category.nom).all()

    @staticmethod
    def trouver(category_id: int) -> Optional[Category]:
        return Category.query.get(category_id)

    @staticmethod
    def creer(nom: str, description: str = "") -> Category:
        cat = Category(nom=nom.strip(), description=description.strip())
        db.session.add(cat)
        db.session.commit()
        return cat

    @staticmethod
    def modifier(cat: Category, nom: str, description: str) -> Category:
        cat.nom = nom.strip()
        cat.description = description.strip()
        db.session.commit()
        return cat

    @staticmethod
    def supprimer(cat: Category) -> None:
        db.session.delete(cat)
        db.session.commit()
