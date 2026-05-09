"""Authentification (connexion / déconnexion)."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user

from app.services.user_service import UserService

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_input = request.form.get("login", "").strip()
        mot_de_passe = request.form.get("mot_de_passe", "")
        user = UserService.authentifier(login_input, mot_de_passe)
        if user:
            login_user(user)
            flash(f"Bienvenue {user.prenom} !", "success")
            return redirect(url_for("public.accueil"))
        flash("Identifiants invalides.", "danger")
    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("public.accueil"))
