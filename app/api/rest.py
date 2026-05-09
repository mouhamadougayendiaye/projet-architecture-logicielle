"""Service web REST pour la consultation des articles.

Format de réponse :
- ?format=json (défaut)
- ?format=xml
- ou via l'en-tête HTTP Accept (application/xml ou application/json)
"""
from collections import defaultdict

from flask import Blueprint, Response, abort, jsonify, request
from lxml import etree

from app.services.article_service import ArticleService
from app.services.category_service import CategoryService

rest_bp = Blueprint("rest", __name__)


# --------------------------------------------------------------------------
# Utilitaires de sérialisation
# --------------------------------------------------------------------------

def _format_demande() -> str:
    """Détermine le format de sortie demandé par le client."""
    fmt = request.args.get("format")
    if fmt:
        return fmt.lower()
    if "application/xml" in request.headers.get("Accept", ""):
        return "xml"
    return "json"


def _article_vers_xml(article_dict: dict) -> etree.Element:
    elem = etree.Element("article")
    for cle, valeur in article_dict.items():
        sous = etree.SubElement(elem, cle)
        sous.text = "" if valeur is None else str(valeur)
    return elem


def _reponse(donnees, racine_xml: str, item_xml: str = "article") -> Response:
    if _format_demande() == "xml":
        racine = etree.Element(racine_xml)
        if isinstance(donnees, list):
            for item in donnees:
                racine.append(_article_vers_xml(item))
        elif isinstance(donnees, dict):
            # cas catégories : {nom_cat: [articles]}
            for nom_cat, articles in donnees.items():
                cat_elem = etree.SubElement(racine, "categorie", nom=nom_cat)
                for art in articles:
                    cat_elem.append(_article_vers_xml(art))
        xml = etree.tostring(racine, pretty_print=True, xml_declaration=True, encoding="UTF-8")
        return Response(xml, mimetype="application/xml")
    return jsonify(donnees)


# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------

@rest_bp.route("/articles", methods=["GET"])
def lister_articles():
    """Retourne tous les articles."""
    articles = [a.to_dict() for a in ArticleService.lister_tous()]
    return _reponse(articles, racine_xml="articles")


@rest_bp.route("/articles/par-categorie", methods=["GET"])
def lister_articles_groupes():
    """Retourne tous les articles regroupés par catégorie."""
    groupes = defaultdict(list)
    for art in ArticleService.lister_tous():
        nom = art.categorie.nom if art.categorie else "Sans catégorie"
        groupes[nom].append(art.to_dict())
    return _reponse(dict(groupes), racine_xml="categories")


@rest_bp.route("/articles/categorie/<int:category_id>", methods=["GET"])
def lister_par_categorie(category_id):
    """Retourne les articles d'une catégorie donnée."""
    cat = CategoryService.trouver(category_id)
    if not cat:
        abort(404, description="Catégorie introuvable")
    articles = [a.to_dict() for a in cat.articles]
    return _reponse(articles, racine_xml="articles")
