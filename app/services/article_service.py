"""Service Article : centralise la logique métier liée aux articles."""
from typing import Optional

from app.models import db
from app.models.article import Article


class ArticleService:
    @staticmethod
    def lister_pagines(page: int = 1, par_page: int = 5):
        return (
            Article.query.order_by(Article.cree_le.desc())
            .paginate(page=page, per_page=par_page, error_out=False)
        )

    @staticmethod
    def lister_par_categorie(category_id: int, page: int = 1, par_page: int = 5):
        return (
            Article.query.filter_by(category_id=category_id)
            .order_by(Article.cree_le.desc())
            .paginate(page=page, per_page=par_page, error_out=False)
        )

    @staticmethod
    def lister_tous():
        return Article.query.order_by(Article.cree_le.desc()).all()

    @staticmethod
    def trouver(article_id: int) -> Optional[Article]:
        return Article.query.get(article_id)

    @staticmethod
    def creer(titre: str, description: str, contenu: str,
              category_id: int, user_id: int) -> Article:
        article = Article(
            titre=titre.strip(),
            description=description.strip(),
            contenu=contenu.strip(),
            category_id=category_id,
            user_id=user_id,
        )
        db.session.add(article)
        db.session.commit()
        return article

    @staticmethod
    def modifier(article: Article, titre: str, description: str,
                 contenu: str, category_id: int) -> Article:
        article.titre = titre.strip()
        article.description = description.strip()
        article.contenu = contenu.strip()
        article.category_id = category_id
        db.session.commit()
        return article

    @staticmethod
    def supprimer(article: Article) -> None:
        db.session.delete(article)
        db.session.commit()
