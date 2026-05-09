"""Application cliente Tkinter pour la gestion des utilisateurs.

Au lancement, demande login/mot de passe et appelle le service SOAP
d'authentification. Si l'utilisateur est administrateur, demande le
jeton d'accès aux services restreints puis ouvre l'IHM de gestion.

Lancement :
    py client/app_client.py
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from soap_client import SoapClient, SoapError

URL_SOAP = "http://127.0.0.1:5000/soap"
ROLES = ("visiteur", "editeur", "administrateur")


# ==========================================================================
# Boîte de dialogue de connexion
# ==========================================================================

class FenetreLogin(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Connexion - Gestion des utilisateurs")
        self.geometry("360x240")
        self.resizable(False, False)
        self.client_authentifie: SoapClient | None = None

        ttk.Label(self, text="Service SOAP :", font=("Segoe UI", 10, "bold")).pack(pady=(15, 0))
        ttk.Label(self, text=URL_SOAP, foreground="gray").pack()

        cadre = ttk.Frame(self)
        cadre.pack(pady=15, padx=20, fill="x")

        ttk.Label(cadre, text="Login").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_login = ttk.Entry(cadre)
        self.entry_login.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(cadre, text="Mot de passe").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_mdp = ttk.Entry(cadre, show="*")
        self.entry_mdp.grid(row=1, column=1, sticky="ew", pady=4)
        cadre.columnconfigure(1, weight=1)

        ttk.Button(self, text="Se connecter", command=self._connecter).pack(pady=10)
        self.entry_login.focus()
        self.bind("<Return>", lambda _e: self._connecter())

    def _connecter(self):
        login = self.entry_login.get().strip()
        mdp = self.entry_mdp.get()
        if not login or not mdp:
            messagebox.showwarning("Champs requis", "Veuillez saisir login et mot de passe.")
            return

        # 1. authentification (sans jeton)
        client = SoapClient(URL_SOAP)
        try:
            res = client.authentifier(login, mdp)
        except SoapError as e:
            messagebox.showerror("Erreur SOAP", str(e))
            return

        if not res["succes"]:
            messagebox.showerror("Échec", "Identifiants invalides.")
            return
        if res["role"] != "administrateur":
            messagebox.showerror(
                "Accès refusé",
                f"Seuls les administrateurs peuvent gérer les utilisateurs.\n"
                f"Rôle détecté : {res['role']}",
            )
            return

        # 2. demande du jeton d'accès aux opérations restreintes
        token = simpledialog.askstring(
            "Jeton d'accès",
            "Veuillez saisir un jeton d'authentification valide\n"
            "(généré depuis la page d'administration du site) :",
            parent=self,
        )
        if not token:
            return

        client_auth = SoapClient(URL_SOAP, token=token.strip())
        try:
            client_auth.lister_utilisateurs()  # validation : tente une op restreinte
        except SoapError as e:
            messagebox.showerror("Jeton invalide", str(e))
            return

        self.client_authentifie = client_auth
        self.destroy()


# ==========================================================================
# Fenêtre principale de gestion
# ==========================================================================

class FenetreGestion(tk.Tk):
    def __init__(self, client: SoapClient):
        super().__init__()
        self.client = client
        self.title("Gestion des utilisateurs")
        self.geometry("820x460")

        barre = ttk.Frame(self)
        barre.pack(fill="x", padx=10, pady=8)
        ttk.Button(barre, text="Rafraîchir", command=self.rafraichir).pack(side="left")
        ttk.Button(barre, text="+ Ajouter", command=self.ouvrir_ajout).pack(side="left", padx=4)
        ttk.Button(barre, text="Modifier", command=self.ouvrir_modification).pack(side="left", padx=4)
        ttk.Button(barre, text="Supprimer", command=self.supprimer).pack(side="left", padx=4)

        colonnes = ("id", "login", "prenom", "nom", "email", "role")
        self.tree = ttk.Treeview(self, columns=colonnes, show="headings")
        for c, largeur in zip(colonnes, (50, 120, 120, 120, 200, 130)):
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, width=largeur, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.rafraichir()

    # ---- chargement ----

    def rafraichir(self):
        for ligne in self.tree.get_children():
            self.tree.delete(ligne)
        try:
            users = self.client.lister_utilisateurs()
        except SoapError as e:
            messagebox.showerror("Erreur SOAP", str(e))
            return
        for u in users:
            self.tree.insert("", "end", values=(
                u.get("id", ""), u.get("login", ""), u.get("prenom", ""),
                u.get("nom", ""), u.get("email", ""), u.get("role", ""),
            ))

    def _selection(self) -> dict | None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Sélection", "Veuillez sélectionner un utilisateur.")
            return None
        valeurs = self.tree.item(sel[0])["values"]
        return {
            "id": valeurs[0], "login": valeurs[1], "prenom": valeurs[2],
            "nom": valeurs[3], "email": valeurs[4], "role": valeurs[5],
        }

    # ---- actions ----

    def ouvrir_ajout(self):
        DialogueUtilisateur(self, self.client, mode="ajout", on_done=self.rafraichir)

    def ouvrir_modification(self):
        u = self._selection()
        if u:
            DialogueUtilisateur(self, self.client, mode="modification",
                                utilisateur=u, on_done=self.rafraichir)

    def supprimer(self):
        u = self._selection()
        if not u:
            return
        if not messagebox.askyesno("Confirmation",
                                   f"Supprimer l'utilisateur {u['login']} ?"):
            return
        try:
            self.client.supprimer_utilisateur(u["id"])
            self.rafraichir()
        except SoapError as e:
            messagebox.showerror("Erreur SOAP", str(e))


# ==========================================================================
# Dialogue d'ajout / modification
# ==========================================================================

class DialogueUtilisateur(tk.Toplevel):
    def __init__(self, parent, client: SoapClient, mode: str,
                 utilisateur: dict | None = None, on_done=None):
        super().__init__(parent)
        self.title("Ajouter" if mode == "ajout" else "Modifier")
        self.geometry("380x320")
        self.resizable(False, False)
        self.client = client
        self.mode = mode
        self.utilisateur = utilisateur or {}
        self.on_done = on_done
        self.transient(parent)
        self.grab_set()

        self.entries = {}
        champs = [
            ("login", "Login", mode == "ajout"),
            ("prenom", "Prénom", True),
            ("nom", "Nom", True),
            ("email", "Email", True),
            ("mot_de_passe", "Mot de passe", True),
        ]
        cadre = ttk.Frame(self)
        cadre.pack(padx=15, pady=10, fill="both", expand=True)

        for i, (cle, label, editable) in enumerate(champs):
            ttk.Label(cadre, text=label).grid(row=i, column=0, sticky="w", pady=3)
            e = ttk.Entry(cadre, show="*" if cle == "mot_de_passe" else "")
            e.grid(row=i, column=1, sticky="ew", pady=3)
            if cle in self.utilisateur and cle != "mot_de_passe":
                e.insert(0, self.utilisateur.get(cle, ""))
            if not editable:
                e.config(state="disabled")
            self.entries[cle] = e

        ttk.Label(cadre, text="Rôle").grid(row=len(champs), column=0, sticky="w", pady=3)
        self.combo_role = ttk.Combobox(cadre, values=ROLES, state="readonly")
        self.combo_role.grid(row=len(champs), column=1, sticky="ew", pady=3)
        self.combo_role.set(self.utilisateur.get("role", "visiteur"))

        cadre.columnconfigure(1, weight=1)

        if mode == "modification":
            ttk.Label(cadre, text="(Mot de passe : laisser vide pour ne pas changer)",
                      foreground="gray", font=("Segoe UI", 8)).grid(row=len(champs)+1,
                                                                     column=0, columnspan=2, pady=5)

        boutons = ttk.Frame(self)
        boutons.pack(pady=8)
        ttk.Button(boutons, text="Enregistrer", command=self._valider).pack(side="left", padx=5)
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=5)

    def _valider(self):
        donnees = {cle: e.get().strip() for cle, e in self.entries.items()}
        donnees["role"] = self.combo_role.get()
        try:
            if self.mode == "ajout":
                if not all([donnees["login"], donnees["prenom"], donnees["nom"],
                            donnees["email"], donnees["mot_de_passe"]]):
                    messagebox.showwarning("Champs requis", "Tous les champs sont obligatoires.")
                    return
                self.client.ajouter_utilisateur(
                    donnees["login"], donnees["nom"], donnees["prenom"],
                    donnees["email"], donnees["mot_de_passe"], donnees["role"],
                )
            else:
                self.client.modifier_utilisateur(
                    self.utilisateur["id"], donnees["nom"], donnees["prenom"],
                    donnees["email"], donnees["role"], donnees["mot_de_passe"],
                )
            if self.on_done:
                self.on_done()
            self.destroy()
        except SoapError as e:
            messagebox.showerror("Erreur SOAP", str(e))


# ==========================================================================
# Point d'entrée
# ==========================================================================

def main():
    fenetre_login = FenetreLogin()
    fenetre_login.mainloop()
    if fenetre_login.client_authentifie:
        FenetreGestion(fenetre_login.client_authentifie).mainloop()


if __name__ == "__main__":
    main()
