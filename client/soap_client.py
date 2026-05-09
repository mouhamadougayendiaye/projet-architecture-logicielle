"""Client SOAP minimaliste construit avec requests + lxml.

Encapsule la construction des enveloppes et le parsing des réponses
afin que le code de l'IHM reste simple.
"""
from __future__ import annotations

import requests
from lxml import etree

NS_SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
NS_TNS = "http://actu.app/soap/users"
NS_WSSE = "http://actu.app/soap/security"


class SoapError(Exception):
    """Levée quand le serveur renvoie un Fault SOAP ou une erreur HTTP."""


class SoapClient:
    def __init__(self, url: str, token: str | None = None, timeout: float = 10.0):
        self.url = url
        self.token = token
        self.timeout = timeout

    # ---- construction des enveloppes ----

    def _build_envelope(self, op: str, parametres: dict) -> bytes:
        env = etree.Element(
            f"{{{NS_SOAP}}}Envelope",
            nsmap={"soap": NS_SOAP, "tns": NS_TNS, "wsse": NS_WSSE},
        )
        if self.token:
            header = etree.SubElement(env, f"{{{NS_SOAP}}}Header")
            etree.SubElement(header, f"{{{NS_WSSE}}}Token").text = self.token
        body = etree.SubElement(env, f"{{{NS_SOAP}}}Body")
        op_elem = etree.SubElement(body, f"{{{NS_TNS}}}{op}")
        for cle, valeur in parametres.items():
            etree.SubElement(op_elem, cle).text = "" if valeur is None else str(valeur)
        return etree.tostring(env, xml_declaration=True, encoding="UTF-8")

    # ---- envoi + parsing ----

    def _appeler(self, op: str, parametres: dict) -> etree.Element:
        body = self._build_envelope(op, parametres)
        headers = {"Content-Type": "text/xml; charset=utf-8", "SOAPAction": op}
        try:
            reponse = requests.post(self.url, data=body, headers=headers, timeout=self.timeout)
        except requests.RequestException as e:
            raise SoapError(f"Erreur réseau : {e}") from e

        try:
            envelope = etree.fromstring(reponse.content)
        except etree.XMLSyntaxError as e:
            raise SoapError(f"Réponse XML invalide : {e}") from e

        body_elem = envelope.find(f"{{{NS_SOAP}}}Body")
        if body_elem is None or len(body_elem) == 0:
            raise SoapError("Réponse SOAP vide")

        premier = body_elem[0]
        if etree.QName(premier).localname == "Fault":
            code = premier.findtext("faultcode", default="?")
            msg = premier.findtext("faultstring", default="")
            raise SoapError(f"[{code}] {msg}")
        return premier

    # ---- helpers de parsing utilisateurs ----

    @staticmethod
    def _parser_utilisateur(elem: etree.Element) -> dict:
        return {etree.QName(c).localname: (c.text or "") for c in elem}

    # ---- API publique ----

    def authentifier(self, login: str, mot_de_passe: str) -> dict:
        rep = self._appeler("authentifier", {"login": login, "motDePasse": mot_de_passe})
        succes = rep.findtext("succes") == "true"
        role = rep.findtext("role") or ""
        return {"succes": succes, "role": role}

    def lister_utilisateurs(self) -> list[dict]:
        rep = self._appeler("listerUtilisateurs", {})
        return [self._parser_utilisateur(u) for u in rep
                if etree.QName(u).localname == "utilisateur"]

    def ajouter_utilisateur(self, login, nom, prenom, email, mot_de_passe, role) -> dict:
        rep = self._appeler("ajouterUtilisateur", {
            "login": login, "nom": nom, "prenom": prenom,
            "email": email, "motDePasse": mot_de_passe, "role": role,
        })
        for c in rep:
            if etree.QName(c).localname == "utilisateur":
                return self._parser_utilisateur(c)
        return {}

    def modifier_utilisateur(self, user_id, nom, prenom, email, role, mot_de_passe="") -> dict:
        rep = self._appeler("modifierUtilisateur", {
            "id": user_id, "nom": nom, "prenom": prenom,
            "email": email, "role": role, "motDePasse": mot_de_passe,
        })
        for c in rep:
            if etree.QName(c).localname == "utilisateur":
                return self._parser_utilisateur(c)
        return {}

    def supprimer_utilisateur(self, user_id) -> bool:
        rep = self._appeler("supprimerUtilisateur", {"id": user_id})
        return rep.findtext("succes") == "true"
