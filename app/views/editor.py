"""Espace éditeur : CRUD articles et catégories."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.models.user import Role
from app.services.article_service import ArticleService
from app.services.category_service import CategoryService
from app.views.decorators import role_requis

editor_bp = Blueprint("editor", __name__)


@editor_bp.route("/")
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def dashboard():
    return render_template(
        "editor/dashboard.html",
        articles=ArticleService.lister_tous(),
        categories=CategoryService.lister(),
    )


# ---------- Articles ----------

@editor_bp.route("/articles/nouveau", methods=["GET", "POST"])
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def article_nouveau():
    categories = CategoryService.lister()
    if request.method == "POST":
        try:
            ArticleService.creer(
                titre=request.form["titre"],
                description=request.form["description"],
                contenu=request.form["contenu"],
                category_id=int(request.form["category_id"]),
                user_id=current_user.id,
            )
            flash("Article créé.", "success")
            return redirect(url_for("editor.dashboard"))
        except (KeyError, ValueError) as e:
            flash(f"Données invalides : {e}", "danger")
    return render_template("editor/article_form.html", article=None, categories=categories)


@editor_bp.route("/articles/<int:article_id>/modifier", methods=["GET", "POST"])
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def article_modifier(article_id):
    article = ArticleService.trouver(article_id)
    if not article:
        abort(404)
    categories = CategoryService.lister()
    if request.method == "POST":
        try:
            ArticleService.modifier(
                article,
                titre=request.form["titre"],
                description=request.form["description"],
                contenu=request.form["contenu"],
                category_id=int(request.form["category_id"]),
            )
            flash("Article mis à jour.", "success")
            return redirect(url_for("editor.dashboard"))
        except (KeyError, ValueError) as e:
            flash(f"Données invalides : {e}", "danger")
    return render_template("editor/article_form.html", article=article, categories=categories)


@editor_bp.route("/articles/<int:article_id>/supprimer", methods=["POST"])
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def article_supprimer(article_id):
    article = ArticleService.trouver(article_id)
    if not article:
        abort(404)
    ArticleService.supprimer(article)
    flash("Article supprimé.", "info")
    return redirect(url_for("editor.dashboard"))


# ---------- Catégories ----------

@editor_bp.route("/categories/nouvelle", methods=["GET", "POST"])
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def categorie_nouvelle():
    if request.method == "POST":
        try:
            CategoryService.creer(
                nom=request.form["nom"],
                description=request.form.get("description", ""),
            )
            flash("Catégorie créée.", "success")
            return redirect(url_for("editor.dashboard"))
        except KeyError as e:
            flash(f"Données invalides : {e}", "danger")
    return render_template("editor/categorie_form.html", categorie=None)


@editor_bp.route("/categories/<int:category_id>/modifier", methods=["GET", "POST"])
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def categorie_modifier(category_id):
    cat = CategoryService.trouver(category_id)
    if not cat:
        abort(404)
    if request.method == "POST":
        try:
            CategoryService.modifier(
                cat,
                nom=request.form["nom"],
                description=request.form.get("description", ""),
            )
            flash("Catégorie mise à jour.", "success")
            return redirect(url_for("editor.dashboard"))
        except KeyError as e:
            flash(f"Données invalides : {e}", "danger")
    return render_template("editor/categorie_form.html", categorie=cat)


@editor_bp.route("/categories/<int:category_id>/supprimer", methods=["POST"])
@login_required
@role_requis(Role.EDITOR, Role.ADMIN)
def categorie_supprimer(category_id):
    cat = CategoryService.trouver(category_id)
    if not cat:
        abort(404)
    if cat.articles:
        flash("Impossible de supprimer : la catégorie contient des articles.", "warning")
        return redirect(url_for("editor.dashboard"))
    CategoryService.supprimer(cat)
    flash("Catégorie supprimée.", "info")
    return redirect(url_for("editor.dashboard"))
