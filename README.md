# Projet d'Architecture Logicielle — Site d'actualités

Site d'actualités complet incluant :
1. **Site web** Flask (visiteurs / éditeurs / administrateurs)
2. **Service web SOAP** (gestion des utilisateurs + authentification)
3. **Service web REST** (consultation des articles, format XML ou JSON)
4. **Application cliente** Python/Tkinter (gestion des utilisateurs via SOAP)

---

## 1. Architecture

```
actu_app/
├── app/
│   ├── __init__.py          ← Application Factory Flask
│   ├── models/              ← Couche persistance (SQLAlchemy)
│   │   ├── user.py          ← User + rôles (visiteur/éditeur/admin)
│   │   ├── article.py
│   │   ├── category.py
│   │   └── token.py         ← Jetons d'auth pour les services web
│   ├── services/            ← Couche métier (logique réutilisable)
│   │   ├── article_service.py
│   │   ├── category_service.py
│   │   ├── user_service.py
│   │   └── token_service.py
│   ├── views/               ← Couche présentation HTML (Blueprints)
│   │   ├── public.py        ← Accueil, article, catégorie
│   │   ├── auth.py          ← Login / logout
│   │   ├── editor.py        ← CRUD articles + catégories
│   │   ├── admin.py         ← CRUD utilisateurs + jetons
│   │   └── decorators.py    ← Contrôle d'accès par rôle
│   ├── api/
│   │   ├── rest.py          ← REST (XML/JSON)
│   │   └── soap.py          ← SOAP (lxml + Flask)
│   └── templates/           ← Jinja2 + Bootstrap 5
├── client/
│   ├── soap_client.py       ← Client SOAP réutilisable
│   └── app_client.py        ← IHM Tkinter
├── config.py
├── init_db.py               ← Initialisation BD + jeu de données
├── run.py                   ← Lance le serveur Flask
└── requirements.txt
```

**Choix d'architecture** : pattern **Application Factory** + **Blueprints** Flask
+ **séparation 3 couches** (models / services / views) afin que la logique métier
soit réutilisable depuis le site, le REST, le SOAP et l'application cliente
sans duplication.

---

## 2. Installation

### Prérequis
- Python 3.10+ (testé sur 3.13)

### Étapes

```powershell
cd actu_app

# 1. Créer un environnement virtuel
py -m venv venv
venv\Scripts\activate

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Initialiser la base de données + jeu de données de démonstration
py init_db.py

# 4. Lancer le serveur Flask
py run.py
```

Le site est accessible sur http://127.0.0.1:5000

---

## 3. Comptes de démonstration

> **Pourquoi des comptes existent déjà ?**
>
> Le sujet précise (citation exacte) :
> > *« Les administrateurs (…) peuvent donc **ajouter**, lister, modifier ou supprimer des utilisateurs. »*
>
> La création de comptes est donc **volontairement réservée à l'administrateur** (pas d'inscription publique — ce serait hors-sujet). Cette fonctionnalité est implémentée dans l'**Espace administrateur** (bouton *+ Nouvel utilisateur*).
>
> Le script `init_db.py` insère trois comptes de démonstration pour que la correction puisse démarrer immédiatement (sans ça, la base serait vide et personne, pas même l'admin, ne pourrait se connecter pour créer les autres). Ces comptes peuvent ensuite être supprimés ou modifiés par l'admin.

| Login    | Mot de passe | Rôle           |
|----------|--------------|----------------|
| admin    | admin123     | administrateur |
| editeur  | editeur123   | éditeur        |
| visiteur | visiteur123  | visiteur       |

Pour utiliser les services SOAP restreints (et l'application cliente),
connectez-vous d'abord en tant qu'**admin** sur le site, puis générez un
jeton depuis l'espace d'administration.

### Scénario de test recommandé

1. Lancer `py init_db.py` puis `py run.py`.
2. Naviguer le site en **visiteur** (sans connexion) : accueil, articles, catégories.
3. Se connecter en **éditeur** → onglet *Éditeur* → créer/modifier/supprimer articles et catégories.
4. Se connecter en **admin** → onglet *Admin* → **créer un nouvel utilisateur** (par exemple un éditeur supplémentaire), puis **générer un jeton**.
5. Tester les services REST dans le navigateur (`/api/articles`).
6. Lancer l'application cliente : `py client/app_client.py` → se connecter en admin → coller le jeton → gérer les utilisateurs via SOAP.

---

## 4. Site web — Fonctionnalités

| Profil          | Accès                                                                     |
|-----------------|---------------------------------------------------------------------------|
| Visiteur        | Accueil paginée, article détaillé, navigation par catégorie               |
| Éditeur         | Visiteur + CRUD articles + CRUD catégories                                |
| Administrateur  | Éditeur + CRUD utilisateurs + génération/suppression de jetons d'API      |

- Pagination « précédent / suivant » sur l'accueil et les pages catégorie
- Authentification via session Flask + hash bcrypt-style (`werkzeug.security`)
- Décorateur `@role_requis` pour le contrôle d'accès

---

## 5. Service web REST

Endpoint : `http://127.0.0.1:5000/api/...`

Le format de réponse se choisit via `?format=xml` / `?format=json`
(JSON par défaut), ou via l'en-tête HTTP `Accept: application/xml`.

| Méthode | URL                                       | Description                            |
|---------|-------------------------------------------|----------------------------------------|
| GET     | `/api/articles`                           | Tous les articles                      |
| GET     | `/api/articles/par-categorie`             | Articles regroupés par catégorie       |
| GET     | `/api/articles/categorie/<id>`            | Articles d'une catégorie donnée        |

### Exemples

```bash
# JSON (par défaut)
curl http://127.0.0.1:5000/api/articles

# XML
curl http://127.0.0.1:5000/api/articles?format=xml
curl -H "Accept: application/xml" http://127.0.0.1:5000/api/articles/par-categorie

# Catégorie 1
curl http://127.0.0.1:5000/api/articles/categorie/1
```

---

## 6. Service web SOAP

Endpoint : `http://127.0.0.1:5000/soap` (POST)

| Opération              | Jeton ? | Description                              |
|------------------------|---------|------------------------------------------|
| `authentifier`         | Non     | Vérifie login/mot de passe + retourne le rôle |
| `listerUtilisateurs`   | Oui     | Liste tous les utilisateurs              |
| `ajouterUtilisateur`   | Oui     | Crée un utilisateur                      |
| `modifierUtilisateur`  | Oui     | Modifie un utilisateur existant          |
| `supprimerUtilisateur` | Oui     | Supprime un utilisateur                  |

Le jeton est transmis dans l'en-tête SOAP `<wsse:Token>` (espace de noms
`http://actu.app/soap/security`).

### Exemple — authentification

```xml
POST /soap HTTP/1.1
Content-Type: text/xml; charset=utf-8

<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
               xmlns:tns="http://actu.app/soap/users">
  <soap:Body>
    <tns:authentifier>
      <login>admin</login>
      <motDePasse>admin123</motDePasse>
    </tns:authentifier>
  </soap:Body>
</soap:Envelope>
```

### Exemple — opération restreinte (avec jeton)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
               xmlns:tns="http://actu.app/soap/users"
               xmlns:wsse="http://actu.app/soap/security">
  <soap:Header>
    <wsse:Token>jeton-genere-depuis-l-espace-admin</wsse:Token>
  </soap:Header>
  <soap:Body>
    <tns:listerUtilisateurs/>
  </soap:Body>
</soap:Envelope>
```

---

## 7. Application cliente Python

```powershell
# Le serveur Flask doit être lancé dans une autre console
cd actu_app
venv\Scripts\activate
py client/app_client.py
```

**Scénario** :
1. La fenêtre de connexion demande login/mot de passe.
2. Appel SOAP `authentifier` → vérification du rôle administrateur.
3. Si OK, demande du jeton d'accès aux services restreints.
4. Validation du jeton via un appel `listerUtilisateurs`.
5. Ouverture de l'IHM de gestion (lister, ajouter, modifier, supprimer).

Toutes les opérations passent exclusivement par les services web SOAP.

---

## 8. Choix techniques notables

- **Flask + Application Factory** : démarrage configurable, testabilité,
  extension propre via Blueprints.
- **SQLAlchemy / SQLite** : zéro configuration, base portable dans un
  fichier unique.
- **Werkzeug `generate_password_hash`** : hachage des mots de passe
  (jamais stockés en clair).
- **SOAP « manuel » avec lxml** : contrôle total des enveloppes,
  pas de dépendance lourde (Spyne) qui pose problème sur Python 3.13.
- **Décorateurs `@role_requis`** : contrôle d'accès déclaratif et lisible.
- **Couche service** : la logique métier est séparée des routes, donc
  réutilisable depuis le SOAP, le REST et le web sans duplication.
- **Tokens via `secrets.token_urlsafe`** : génération cryptographiquement
  sûre (pas de `random` ni d'UUID prévisible).

---

## 9. Auteur

Projet réalisé dans le cadre du cours d'**Architecture Logicielle**.
