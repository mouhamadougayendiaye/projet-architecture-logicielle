"""Espace administrateur : gestion des utilisateurs et des jetons."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.models.user import Role
from app.services.token_service import TokenService
from app.services.user_service import UserAlreadyExists, UserService
from app.views.decorators import role_requis

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
@login_required
@role_requis(Role.ADMIN)
def dashboard():
    return render_template(
        "admin/dashboard.html",
        utilisateurs=UserService.lister(),
        tokens=TokenService.lister(),
        roles=Role.ALL,
    )


# ---------- Utilisateurs ----------

@admin_bp.route("/utilisateurs/nouveau", methods=["GET", "POST"])
@login_required
@role_requis(Role.ADMIN)
def user_nouveau():
    if request.method == "POST":
        try:
            UserService.creer(
                login=request.form["login"],
                nom=request.form["nom"],
                prenom=request.form["prenom"],
                email=request.form["email"],
                mot_de_passe=request.form["mot_de_passe"],
                role=request.form.get("role", Role.VISITOR),
            )
            flash("Utilisateur créé.", "success")
            return redirect(url_for("admin.dashboard"))
        except (UserAlreadyExists, ValueError, KeyError) as e:
            flash(str(e), "danger")
    return render_template("admin/user_form.html", utilisateur=None, roles=Role.ALL)


@admin_bp.route("/utilisateurs/<int:user_id>/modifier", methods=["GET", "POST"])
@login_required
@role_requis(Role.ADMIN)
def user_modifier(user_id):
    user = UserService.trouver(user_id)
    if not user:
        abort(404)
    if request.method == "POST":
        try:
            UserService.modifier(
                user,
                nom=request.form["nom"],
                prenom=request.form["prenom"],
                email=request.form["email"],
                role=request.form.get("role", user.role),
                mot_de_passe=request.form.get("mot_de_passe") or None,
            )
            flash("Utilisateur mis à jour.", "success")
            return redirect(url_for("admin.dashboard"))
        except (ValueError, KeyError) as e:
            flash(str(e), "danger")
    return render_template("admin/user_form.html", utilisateur=user, roles=Role.ALL)


@admin_bp.route("/utilisateurs/<int:user_id>/supprimer", methods=["POST"])
@login_required
@role_requis(Role.ADMIN)
def user_supprimer(user_id):
    user = UserService.trouver(user_id)
    if not user:
        abort(404)
    if user.id == current_user.id:
        flash("Vous ne pouvez pas vous supprimer vous-même.", "warning")
        return redirect(url_for("admin.dashboard"))
    UserService.supprimer(user)
    flash("Utilisateur supprimé.", "info")
    return redirect(url_for("admin.dashboard"))


# ---------- Jetons d'authentification ----------

@admin_bp.route("/tokens/generer", methods=["POST"])
@login_required
@role_requis(Role.ADMIN)
def token_generer():
    description = request.form.get("description", "")
    token = TokenService.generer(description)
    flash(f"Nouveau jeton généré : {token.valeur}", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/tokens/<int:token_id>/supprimer", methods=["POST"])
@login_required
@role_requis(Role.ADMIN)
def token_supprimer(token_id):
    if TokenService.supprimer(token_id):
        flash("Jeton supprimé.", "info")
    else:
        flash("Jeton introuvable.", "warning")
    return redirect(url_for("admin.dashboard"))
