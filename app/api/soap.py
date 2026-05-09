"""Service web SOAP pour la gestion des utilisateurs et l'authentification.

Opérations exposées :
- authentifier(login, motDePasse)            -> public
- listerUtilisateurs()                       -> jeton requis
- ajouterUtilisateur(login, nom, prenom,
                      email, motDePasse, role) -> jeton requis
- modifierUtilisateur(id, nom, prenom,
                       email, role, motDePasse) -> jeton requis
- supprimerUtilisateur(id)                   -> jeton requis

Le jeton est transmis dans l'en-tête SOAP <wsse:Token>.
"""
from __future__ import annotations

from flask import Blueprint, Response, request
from lxml import etree

from app.services.token_service import TokenService
from app.services.user_service import (
    UserAlreadyExists,
    UserNotFound,
    UserService,
)

soap_bp = Blueprint("soap", __name__)

NS_SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
NS_TNS = "http://actu.app/soap/users"
NS_WSSE = "http://actu.app/soap/security"

NSMAP = {"soap": NS_SOAP, "tns": NS_TNS, "wsse": NS_WSSE}


# --------------------------------------------------------------------------
# Helpers de construction d'enveloppes SOAP
# --------------------------------------------------------------------------

def _envelope(body_children) -> bytes:
    env = etree.Element(f"{{{NS_SOAP}}}Envelope", nsmap={"soap": NS_SOAP, "tns": NS_TNS})
    body = etree.SubElement(env, f"{{{NS_SOAP}}}Body")
    if isinstance(body_children, list):
        for c in body_children:
            body.append(c)
    else:
        body.append(body_children)
    return etree.tostring(env, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def _fault(code: str, message: str, http_status: int = 500) -> Response:
    fault = etree.Element(f"{{{NS_SOAP}}}Fault")
    etree.SubElement(fault, "faultcode").text = code
    etree.SubElement(fault, "faultstring").text = message
    return Response(_envelope(fault), status=http_status, mimetype="text/xml; charset=utf-8")


def _user_to_xml(user) -> etree.Element:
    elem = etree.Element(f"{{{NS_TNS}}}utilisateur")
    for cle, valeur in user.to_dict().items():
        etree.SubElement(elem, cle).text = "" if valeur is None else str(valeur)
    return elem


def _extraire_token(envelope: etree.Element) -> str | None:
    """Cherche <wsse:Token> dans l'en-tête SOAP."""
    header = envelope.find(f"{{{NS_SOAP}}}Header")
    if header is None:
        return None
    token_elem = header.find(f"{{{NS_WSSE}}}Token")
    return token_elem.text.strip() if token_elem is not None and token_elem.text else None


def _premiere_balise_body(envelope: etree.Element) -> etree.Element | None:
    body = envelope.find(f"{{{NS_SOAP}}}Body")
    if body is None or len(body) == 0:
        return None
    return body[0]


def _texte(elem: etree.Element, balise: str, defaut: str = "") -> str:
    """Récupère le texte d'une sous-balise (avec ou sans namespace)."""
    if elem is None:
        return defaut
    for enfant in elem:
        # On compare uniquement le nom local (sans le namespace)
        nom_local = etree.QName(enfant).localname
        if nom_local == balise:
            return enfant.text.strip() if enfant.text else defaut
    return defaut


# --------------------------------------------------------------------------
# Opérations métier
# --------------------------------------------------------------------------

def _op_authentifier(params: etree.Element) -> etree.Element:
    login = _texte(params, "login")
    mot_de_passe = _texte(params, "motDePasse")
    user = UserService.authentifier(login, mot_de_passe)

    reponse = etree.Element(f"{{{NS_TNS}}}authentifierReponse")
    if user:
        etree.SubElement(reponse, "succes").text = "true"
        etree.SubElement(reponse, "role").text = user.role
        reponse.append(_user_to_xml(user))
    else:
        etree.SubElement(reponse, "succes").text = "false"
        etree.SubElement(reponse, "role").text = ""
    return reponse


def _op_lister_utilisateurs(_params: etree.Element) -> etree.Element:
    reponse = etree.Element(f"{{{NS_TNS}}}listerUtilisateursReponse")
    for user in UserService.lister():
        reponse.append(_user_to_xml(user))
    return reponse


def _op_ajouter_utilisateur(params: etree.Element) -> etree.Element:
    user = UserService.creer(
        login=_texte(params, "login"),
        nom=_texte(params, "nom"),
        prenom=_texte(params, "prenom"),
        email=_texte(params, "email"),
        mot_de_passe=_texte(params, "motDePasse"),
        role=_texte(params, "role", "visiteur"),
    )
    reponse = etree.Element(f"{{{NS_TNS}}}ajouterUtilisateurReponse")
    reponse.append(_user_to_xml(user))
    return reponse


def _op_modifier_utilisateur(params: etree.Element) -> etree.Element:
    user_id = int(_texte(params, "id"))
    user = UserService.trouver(user_id)
    if not user:
        raise UserNotFound(f"Utilisateur {user_id} introuvable")
    UserService.modifier(
        user,
        nom=_texte(params, "nom", user.nom),
        prenom=_texte(params, "prenom", user.prenom),
        email=_texte(params, "email", user.email),
        role=_texte(params, "role", user.role),
        mot_de_passe=_texte(params, "motDePasse") or None,
    )
    reponse = etree.Element(f"{{{NS_TNS}}}modifierUtilisateurReponse")
    reponse.append(_user_to_xml(user))
    return reponse


def _op_supprimer_utilisateur(params: etree.Element) -> etree.Element:
    user_id = int(_texte(params, "id"))
    user = UserService.trouver(user_id)
    if not user:
        raise UserNotFound(f"Utilisateur {user_id} introuvable")
    UserService.supprimer(user)
    reponse = etree.Element(f"{{{NS_TNS}}}supprimerUtilisateurReponse")
    etree.SubElement(reponse, "succes").text = "true"
    return reponse


OPERATIONS = {
    "authentifier": (_op_authentifier, False),  # (handler, jeton_requis)
    "listerUtilisateurs": (_op_lister_utilisateurs, True),
    "ajouterUtilisateur": (_op_ajouter_utilisateur, True),
    "modifierUtilisateur": (_op_modifier_utilisateur, True),
    "supprimerUtilisateur": (_op_supprimer_utilisateur, True),
}


# --------------------------------------------------------------------------
# Endpoint SOAP
# --------------------------------------------------------------------------

@soap_bp.route("", methods=["POST"], strict_slashes=False)
def soap_endpoint():
    try:
        envelope = etree.fromstring(request.data)
    except etree.XMLSyntaxError as e:
        return _fault("Client", f"XML invalide : {e}", 400)

    operation_elem = _premiere_balise_body(envelope)
    if operation_elem is None:
        return _fault("Client", "Body SOAP vide", 400)

    op_name = etree.QName(operation_elem).localname
    if op_name not in OPERATIONS:
        return _fault("Client", f"Opération inconnue : {op_name}", 400)

    handler, jeton_requis = OPERATIONS[op_name]

    if jeton_requis:
        token = _extraire_token(envelope)
        if not TokenService.est_valide(token):
            return _fault(
                "Client.AuthFailed",
                "Jeton d'authentification manquant ou invalide.",
                401,
            )

    try:
        reponse = handler(operation_elem)
    except UserAlreadyExists as e:
        return _fault("Client.Conflict", str(e), 409)
    except UserNotFound as e:
        return _fault("Client.NotFound", str(e), 404)
    except (ValueError, KeyError) as e:
        return _fault("Client.BadRequest", str(e), 400)

    return Response(_envelope(reponse), mimetype="text/xml; charset=utf-8")
