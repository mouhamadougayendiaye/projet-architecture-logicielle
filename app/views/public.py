"""Routes publiques accessibles aux visiteurs."""
from flask import Blueprint, abort, current_app, render_template, request

from app.services.article_service import ArticleService
from app.services.category_service import CategoryService

public_bp = Blueprint("public", __name__)


@public_bp.app_context_processor
def injecter_categories():
    """Rend la liste des catégories disponible dans tous les templates (menu)."""
    return {"toutes_categories": CategoryService.lister()}


@public_bp.route("/")
def accueil():
    page = request.args.get("page", 1, type=int)
    par_page = current_app.config["ARTICLES_PER_PAGE"]
    pagination = ArticleService.lister_pagines(page=page, par_page=par_page)
    return render_template("home.html", pagination=pagination, categorie=None)


@public_bp.route("/article/<int:article_id>")
def article(article_id):
    art = ArticleService.trouver(article_id)
    if not art:
        abort(404)
    return render_template("article.html", article=art)


@public_bp.route("/categorie/<int:category_id>")
def categorie(category_id):
    cat = CategoryService.trouver(category_id)
    if not cat:
        abort(404)
    page = request.args.get("page", 1, type=int)
    par_page = current_app.config["ARTICLES_PER_PAGE"]
    pagination = ArticleService.lister_par_categorie(category_id, page=page, par_page=par_page)
    return render_template("home.html", pagination=pagination, categorie=cat)
