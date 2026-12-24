#!/usr/bin/env python3
"""Un faux serveur SMTP pour les tests : il garde chaque message reçu dans un
fichier JSON, et n'envoie rien. Une adresse qui commence par « refuse » est
rejetée pour de bon (550).

Usage : faux_smtp.py PORT DOSSIER
"""
import json
import pathlib
import socketserver
import sys
import threading

dossier = pathlib.Path(sys.argv[2])
dossier.mkdir(parents=True, exist_ok=True)
verrou = threading.Lock()
nombre = 0


def garder(message):
    global nombre
    with verrou:
        nombre += 1
        provisoire = dossier / f"{nombre:03}.partiel"
        provisoire.write_text(json.dumps(message, ensure_ascii=False), encoding="utf-8")
        provisoire.rename(dossier / f"{nombre:03}.json")


class Session(socketserver.StreamRequestHandler):
    def dire(self, texte):
        self.wfile.write(f"{texte}\r\n".encode())

    def lire_message(self):
        lignes = []
        while True:
            ligne = self.rfile.readline()
            if not ligne or ligne == b".\r\n":
                return b"".join(lignes).decode("utf-8")
            lignes.append(ligne[1:] if ligne.startswith(b"..") else ligne)

    def handle(self):
        expediteur, destinataires = "", []
        self.dire("220 faux-smtp")
        while ligne := self.rfile.readline():
            commande = ligne.decode("utf-8").strip()
            verbe = commande.upper()
            if verbe.startswith(("EHLO", "HELO")):
                self.dire("250 faux-smtp")
            elif verbe.startswith("MAIL FROM:"):
                expediteur, destinataires = commande[10:].split(">")[0].strip(" <"), []
                self.dire("250 ok")
            elif verbe.startswith("RCPT TO:"):
                adresse = commande[8:].split(">")[0].strip(" <")
                if adresse.startswith("refuse"):
                    self.dire("550 adresse inconnue")
                else:
                    destinataires.append(adresse)
                    self.dire("250 ok")
            elif verbe == "DATA":
                self.dire("354 envoyez")
                garder({"from": expediteur, "to": destinataires, "data": self.lire_message()})
                self.dire("250 recu")
            elif verbe == "QUIT":
                self.dire("221 au revoir")
                return
            else:
                self.dire("250 ok")


class Serveur(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


with Serveur(("127.0.0.1", int(sys.argv[1])), Session) as serveur:
    serveur.serve_forever()
