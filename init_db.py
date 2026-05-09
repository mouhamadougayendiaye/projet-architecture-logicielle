"""Initialise la base de données avec un jeu de données de démonstration.

Usage : py init_db.py
"""
import io
import sys
from datetime import datetime, timedelta, timezone

# Force la sortie console en UTF-8 (utile sur Windows / PowerShell)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

from app import create_app
from app.models import db
from app.models.article import Article
from app.models.category import Category
from app.models.user import Role, User


CATEGORIES = [
    ("Politique", "Actualité politique nationale et internationale"),
    ("Économie", "Marchés, finance, entreprises"),
    ("Sport", "Football, athlétisme et autres disciplines"),
    ("Technologie", "Innovation, IA et numérique"),
    ("Culture", "Musique, cinéma, littérature"),
]

UTILISATEURS = [
    ("admin", "Diop", "Aminata", "admin@actu.app", "admin123", Role.ADMIN),
    ("editeur", "Fall", "Moussa", "editeur@actu.app", "editeur123", Role.EDITOR),
    ("visiteur", "Ndiaye", "Cheikh", "cheikh@actu.app", "visiteur123", Role.VISITOR),
]

ARTICLES = [
    ("Politique", "Sommet de la CEDEAO à Dakar",
     "Les chefs d'État se réunissent pour discuter de la situation régionale.",
     "Les dirigeants des pays membres de la CEDEAO se sont réunis ce week-end "
     "à Dakar pour évoquer les enjeux sécuritaires et économiques de la sous-région. "
     "Les discussions ont porté sur la coopération, la libre circulation des biens "
     "et des personnes, ainsi que sur les défis du Sahel."),
    ("Économie", "La croissance s'accélère au troisième trimestre",
     "Le PIB progresse plus vite que prévu, soutenu par l'agriculture et les services.",
     "Les chiffres publiés par l'agence nationale de la statistique font état "
     "d'une croissance de 6,8 % sur le trimestre, portée notamment par une saison "
     "agricole exceptionnelle et un rebond du tourisme."),
    ("Sport", "Victoire historique des Lions en finale",
     "L'équipe nationale s'impose 2-1 et remporte le tournoi continental.",
     "Après un match riche en émotions, les Lions ont remporté le trophée "
     "grâce à un but à la 89e minute. Le sélectionneur a félicité ses joueurs "
     "pour leur engagement et leur discipline tactique."),
    ("Technologie", "L'IA générative bouleverse les entreprises locales",
     "Les PME adoptent massivement les outils d'IA pour gagner en productivité.",
     "Une enquête menée auprès de 200 PME montre que 60 % d'entre elles utilisent "
     "déjà un outil d'IA générative au quotidien. Les principaux usages concernent "
     "la rédaction, le service client et l'analyse de données."),
    ("Culture", "Le festival de jazz revient en force",
     "Trois jours de concerts gratuits prévus dans la capitale.",
     "Le festival international de jazz aura lieu du 15 au 17 du mois prochain. "
     "Une trentaine d'artistes locaux et internationaux sont attendus sur "
     "les différentes scènes installées dans la ville."),
    ("Politique", "Réforme du code électoral : ce qui change",
     "Une nouvelle loi modifie les modalités d'inscription sur les listes.",
     "Le parlement a adopté hier une réforme majeure du code électoral. "
     "Parmi les changements : la dématérialisation de l'inscription, la "
     "biométrie obligatoire et de nouvelles règles de financement des campagnes."),
    ("Économie", "Hausse du prix du carburant à la pompe",
     "Le litre augmente de 50 FCFA suite à la fluctuation des cours mondiaux.",
     "Le ministère du commerce a annoncé une révision à la hausse des prix "
     "du carburant. Cette décision fait suite à la hausse continue des cours "
     "du baril sur les marchés internationaux."),
    ("Technologie", "Lancement d'un nouveau satellite",
     "Le pays renforce ses capacités en observation de la Terre.",
     "Le satellite, développé en partenariat avec une agence européenne, "
     "sera utilisé pour la surveillance agricole, la gestion des catastrophes "
     "naturelles et la cartographie urbaine."),
]


def initialiser():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Catégories
        cats = {}
        for nom, desc in CATEGORIES:
            cat = Category(nom=nom, description=desc)
            db.session.add(cat)
            cats[nom] = cat
        db.session.flush()

        # Utilisateurs
        users = {}
        for login, nom, prenom, email, mdp, role in UTILISATEURS:
            u = User(login=login, nom=nom, prenom=prenom, email=email, role=role)
            u.definir_mot_de_passe(mdp)
            db.session.add(u)
            users[login] = u
        db.session.flush()

        # Articles (anti-datés pour un ordre cohérent)
        for i, (cat_nom, titre, desc, contenu) in enumerate(ARTICLES):
            art = Article(
                titre=titre, description=desc, contenu=contenu,
                category_id=cats[cat_nom].id,
                user_id=users["editeur"].id,
                cree_le=datetime.now(timezone.utc) - timedelta(hours=i * 6),
            )
            db.session.add(art)

        db.session.commit()
        print("Base initialisée avec succès.")
        print(f"  - {len(CATEGORIES)} catégories")
        print(f"  - {len(UTILISATEURS)} utilisateurs")
        print(f"  - {len(ARTICLES)} articles")
        print("\nComptes :")
        for login, _, _, _, mdp, role in UTILISATEURS:
            print(f"  {login:10s} / {mdp:12s}  ({role})")


if __name__ == "__main__":
    initialiser()
