#!/usr/bin/env python3
"""Les e-mails de bout en bout : BLOG, blog-worker et un faux serveur SMTP.

Tout tourne sur une copie du projet, avec des données neuves. Aucun message
ne quitte la machine. Usage : python3 tests/end_to_end/courriels.py
"""
import email
import email.policy
import http.cookiejar
import json
import os
import pathlib
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parents[2]


def port_libre():
    with socket.socket() as prise:
        prise.bind(("127.0.0.1", 0))
        return prise.getsockname()[1]


PORT = port_libre()
PORT_SMTP = port_libre()
SITE = f"http://127.0.0.1:{PORT}"


def verifier(condition, message):
    if not condition:
        raise AssertionError(message)
    print(f"  ok : {message}", flush=True)


def attendre(action, quoi, secondes=60):
    fin = time.monotonic() + secondes
    while time.monotonic() < fin:
        resultat = action()
        if resultat:
            return resultat
        time.sleep(0.3)
    raise AssertionError(f"rien après {secondes} s : {quoi}")


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Visiteur:
    """Un navigateur : ses cookies, et les redirections non suivies."""

    def __init__(self):
        regles = http.cookiejar.DefaultCookiePolicy(secure_protocols=("http", "https"))
        cookies = urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar(regles))
        self.ouvreur = urllib.request.build_opener(cookies, SansRedirection)

    def demander(self, methode, chemin, corps=None, sorte=None):
        entetes = {"User-Agent": "Mozilla/5.0 (test BLOG)"}
        if sorte:
            entetes["Content-Type"] = sorte
        requete = urllib.request.Request(SITE + chemin, data=corps, method=methode, headers=entetes)
        try:
            with self.ouvreur.open(requete, timeout=30) as reponse:
                return reponse.status, reponse.read().decode()
        except urllib.error.HTTPError as erreur:
            return erreur.code, erreur.read().decode()

    def lire(self, chemin):
        return self.demander("GET", chemin)

    def formulaire(self, chemin, **champs):
        corps = urllib.parse.urlencode(champs).encode()
        return self.demander("POST", chemin, corps, "application/x-www-form-urlencoded")

    def api(self, methode, chemin, donnees=None, attendu=200):
        corps = json.dumps(donnees or {}).encode() if methode != "GET" else None
        statut, texte = self.demander(methode, "/api/v1" + chemin, corps, "application/json")
        if statut != attendu:
            raise AssertionError(f"{methode} {chemin} : {statut} au lieu de {attendu} : {texte[:500]}")
        return json.loads(texte)

    def creer_compte(self, nom, adresse, mot_de_passe):
        statut, texte = self.formulaire(
            "/register", name=nom, email=adresse, password=mot_de_passe, password_confirmation=mot_de_passe
        )
        verifier(statut == 303, f"{nom} crée son compte (statut {statut})")


def recus(dossier):
    messages = []
    for fichier in sorted(dossier.glob("*.json")):
        enveloppe = json.loads(fichier.read_text(encoding="utf-8"))
        message = email.message_from_string(enveloppe["data"], policy=email.policy.default)
        messages.append({
            "de": enveloppe["from"],
            "a": enveloppe["to"],
            "sujet": str(message["subject"]),
            "texte": message.get_content(),
            "entetes": message,
        })
    return messages


def courrier(dossier, adresse, sujet):
    def chercher():
        trouves = [m for m in recus(dossier) if m["a"] == [adresse] and m["sujet"] == sujet]
        return trouves[-1] if trouves else None

    trouve = attendre(chercher, f"« {sujet} » pour {adresse}")
    print(f"  ok : « {sujet} » transmis à {adresse}", flush=True)
    return trouve


def lien(message, debut):
    trouve = re.search(re.escape(SITE) + r"(" + re.escape(debut) + r"\S+)", message["texte"])
    if not trouve:
        raise AssertionError(f"aucun lien {debut} dans : {message['texte']}")
    return trouve.group(1)


def parcours(dossier):
    print("Vérification d'adresse", flush=True)
    ada = Visiteur()
    ada.creer_compte("Ada", "ada@example.com", "premier-mot-de-passe-42")
    statut, _ = ada.lire("/studio")
    verifier(statut == 200, "le studio s'ouvre")
    message = courrier(dossier, "ada@example.com", "Vérifiez votre adresse e-mail")
    verifier(message["de"] == "blog@example.com", "l'expéditeur est celui des réglages")
    chemin = lien(message, "/verify-email/")
    verifier(Visiteur().lire(chemin)[0] == 200, "le lien ouvre une page")
    verifier("n'est pas vérifiée" in ada.lire("/studio/emails")[1].replace("&#39;", "'"), "ouvrir le lien ne suffit pas")
    verifier(Visiteur().formulaire(chemin)[0] == 200, "le bouton confirme l'adresse")
    verifier("est vérifiée" in ada.lire("/studio/emails")[1], "l'adresse est vérifiée")
    verifier(Visiteur().formulaire(chemin)[0] == 404, "le lien ne sert qu'une fois")

    print("Notification", flush=True)
    blog = ada.api("POST", "/blogs", {"name": "Journal", "slug": "journal"}, 201)
    article = ada.api("POST", f"/blogs/{blog['id']}/articles", {"title": "Un"}, 201)
    ada.api("POST", f"/articles/{article['id']}/publish")
    bob = Visiteur()
    bob.creer_compte("Bob", "bob@example.com", "mot-de-passe-de-bob-42")
    bob.api("POST", f"/articles/{article['id']}/comments", {"content": "Bravo"}, 201)
    message = courrier(dossier, "ada@example.com", "Nouveau commentaire sur votre article")
    verifier(f"{SITE}/studio" in message["texte"], "le message mène au studio")

    print("Mot de passe oublié", flush=True)
    verifier(Visiteur().formulaire("/forgot-password", email="ada@example.com")[0] == 200, "la demande est reçue")
    message = courrier(dossier, "ada@example.com", "Choisir un nouveau mot de passe")
    adresse = urllib.parse.urlsplit(lien(message, "/reset-password"))
    jeton = urllib.parse.parse_qs(adresse.query)["token"][0]
    nouveau = "second-mot-de-passe-42"
    statut, _ = Visiteur().formulaire("/reset-password", token=jeton, password=nouveau, password_confirmation=nouveau)
    verifier(statut in (200, 303), "le mot de passe est changé")
    ada = Visiteur()
    ada.formulaire("/login", email="ada@example.com", password=nouveau)
    verifier(ada.lire("/studio")[0] == 200, "le nouveau mot de passe ouvre le studio")

    print("Newsletter", flush=True)
    liste = ada.api("POST", f"/blogs/{blog['id']}/newsletter/lists", {"name": "Lettre"}, 201)
    page = f"/newsletter/lists/{liste['id']}"
    for adresse in ("carol@example.com", "refuse@example.com"):
        verifier(Visiteur().formulaire(page, email=adresse, consent="yes")[0] == 200, f"{adresse} demande l'inscription")
    message = courrier(dossier, "carol@example.com", "Confirmez votre inscription")
    verifier(Visiteur().formulaire(lien(message, "/newsletter/confirm/"))[0] == 200, "l'inscription est confirmée")

    def adresse_refusee():
        abonnes = ada.api("GET", f"{page}/subscribers")["items"]
        return any(a["email"] == "refuse@example.com" and a["status"] == "bounced" for a in abonnes)

    attendre(adresse_refusee, "l'adresse refusée est écartée")
    print("  ok : l'adresse refusée est écartée", flush=True)

    lettre = {"subject": "Nouvelles d'été", "body": "Voici les nouveautés."}
    campagne = ada.api("POST", f"{page}/campaigns", lettre, 201)
    envoi = ada.api("POST", f"/newsletter/campaigns/{campagne['id']}/send", attendu=202)
    verifier(envoi["queued"] == 1, "seule l'abonnée confirmée est destinataire")
    message = courrier(dossier, "carol@example.com", "Nouvelles d'été")
    verifier("Voici les nouveautés." in message["texte"], "le texte de la campagne est transmis")
    chemin = lien(message, "/newsletter/unsubscribe/")
    verifier(chemin in str(message["entetes"]["List-Unsubscribe"]), "l'en-tête de désinscription est présent")
    bilan = f"/newsletter/campaigns/{campagne['id']}/statistics"
    attendre(lambda: ada.api("GET", bilan)["sent"] == 1, "la statistique d'envoi")
    print("  ok : la campagne compte un envoi", flush=True)
    ada.api("POST", f"/newsletter/campaigns/{campagne['id']}/send", attendu=409)
    verifier(Visiteur().formulaire(chemin)[0] == 200, "la désinscription est faite")
    suivante = ada.api("POST", f"{page}/campaigns", lettre, 201)
    ada.api("POST", f"/newsletter/campaigns/{suivante['id']}/send", attendu=422)
    print("  ok : plus aucun abonné, plus aucun envoi", flush=True)


def demander_sans_smtp():
    print("Sans SMTP", flush=True)
    dora = Visiteur()
    dora.creer_compte("Dora", "dora@example.com", "mot-de-passe-de-dora-42")
    verifier(dora.lire("/studio")[0] == 200, "le studio s'ouvre sans SMTP")
    verifier("en attente" in dora.lire("/studio/emails")[1], "le studio dit que les messages attendent")
    verifier(Visiteur().formulaire("/forgot-password", email="dora@example.com")[0] == 200, "la demande est reçue")


def repond():
    try:
        return Visiteur().lire("/health")[0] == 200
    except OSError:
        return False


def main():
    temp = pathlib.Path(tempfile.mkdtemp(prefix="blog-courriels-"))
    copie, messages = temp / "blog", temp / "messages"
    shutil.copytree(RACINE, copie, ignore=shutil.ignore_patterns("data", "backups", ".env"))
    shutil.rmtree(copie / "media", ignore_errors=True)
    messages.mkdir()
    reglages = {
        **os.environ,
        "PORT": str(PORT),
        "APP_URL": SITE,
        "APP_KEY": secrets.token_hex(32),
        "MEMORY_ENCRYPTION_KEY": secrets.token_hex(32),
        "MAIL_WORKER_TOKEN": secrets.token_hex(32),
        "SMTP_URL": f"smtp://127.0.0.1:{PORT_SMTP}",
        "SMTP_FROM": "blog@example.com",
        "SMTP_INSECURE": "1",
        "MAIL_POLL_SECONDS": "1",
        "MAIL_PER_MINUTE": "600",
    }
    processus = []
    try:
        faux = [sys.executable, str(copie / "tests/support/faux_smtp.py"), str(PORT_SMTP), str(messages)]
        processus.append(subprocess.Popen(faux))
        servir = ["facile", "serve", ".", "--port", str(PORT)]
        # D'abord sans SMTP : le message attend, puis part une fois SMTP configuré.
        sans_smtp = {nom: valeur for nom, valeur in reglages.items() if not nom.startswith("SMTP_")}
        premier = subprocess.Popen(servir, cwd=copie, env=sans_smtp)
        processus.append(premier)
        attendre(repond, "le démarrage de BLOG sans SMTP")
        demander_sans_smtp()
        verifier(not recus(messages), "rien n'est parti sans SMTP")
        premier.terminate()
        premier.wait(timeout=30)
        processus.append(subprocess.Popen(servir, cwd=copie, env=reglages))
        attendre(repond, "le démarrage de BLOG")
        processus.append(subprocess.Popen(["bash", str(copie / "scripts/blog-worker")], cwd=copie, env=reglages))
        message = courrier(messages, "dora@example.com", "Choisir un nouveau mot de passe")
        verifier("/reset-password" in message["texte"], "le message en attente part avec son lien")
        parcours(messages)
    finally:
        for lance in reversed(processus):
            lance.terminate()
        for lance in processus:
            try:
                lance.wait(timeout=15)
            except subprocess.TimeoutExpired:
                lance.kill()
        shutil.rmtree(temp, ignore_errors=True)
    print("Tous les e-mails ont été transmis.")


if __name__ == "__main__":
    main()
