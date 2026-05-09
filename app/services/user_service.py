"""Service Utilisateur : utilisé par le site, le SOAP et le client."""
from typing import Optional

from app.models import db
from app.models.user import User, Role


class UserAlreadyExists(Exception):
    pass


class UserNotFound(Exception):
    pass


class UserService:
    @staticmethod
    def lister():
        return User.query.order_by(User.login).all()

    @staticmethod
    def trouver(user_id: int) -> Optional[User]:
        return User.query.get(user_id)

    @staticmethod
    def trouver_par_login(login: str) -> Optional[User]:
        return User.query.filter_by(login=login).first()

    @staticmethod
    def authentifier(login: str, mot_de_passe: str) -> Optional[User]:
        user = UserService.trouver_par_login(login)
        if user and user.verifier_mot_de_passe(mot_de_passe):
            return user
        return None

    @staticmethod
    def creer(login: str, nom: str, prenom: str, email: str,
              mot_de_passe: str, role: str = Role.VISITOR) -> User:
        if role not in Role.ALL:
            raise ValueError(f"Rôle invalide : {role}")
        if UserService.trouver_par_login(login):
            raise UserAlreadyExists(f"Login déjà utilisé : {login}")
        if User.query.filter_by(email=email).first():
            raise UserAlreadyExists(f"Email déjà utilisé : {email}")

        user = User(login=login.strip(), nom=nom.strip(),
                    prenom=prenom.strip(), email=email.strip(), role=role)
        user.definir_mot_de_passe(mot_de_passe)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def modifier(user: User, nom: str, prenom: str, email: str,
                 role: str, mot_de_passe: str = None) -> User:
        if role not in Role.ALL:
            raise ValueError(f"Rôle invalide : {role}")
        user.nom = nom.strip()
        user.prenom = prenom.strip()
        user.email = email.strip()
        user.role = role
        if mot_de_passe:
            user.definir_mot_de_passe(mot_de_passe)
        db.session.commit()
        return user

    @staticmethod
    def supprimer(user: User) -> None:
        db.session.delete(user)
        db.session.commit()
