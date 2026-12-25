# Sécurité

Pour signaler une faille, utilisez un avis de sécurité privé sur le dépôt GitHub, pas un ticket public.

Aucun audit de sécurité indépendant n'a été fait.

## En place

| Risque | Protection |
|---|---|
| Mots de passe | Argon2id, par FACILE |
| Force brute | FACILE bloque un compte et une adresse après 5 échecs, pendant 15 minutes |
| Sessions | gardées sur le serveur, cookies `HttpOnly`, révocables |
| Deuxième facteur | TOTP, sur la page du compte |
| CSRF, en-têtes, débit | bouclier de FACILE (`mw.shield`) |
| Accès entre blogs | droits vérifiés dans chaque service, `404` hors périmètre |
| XSS | textes échappés au rendu, aucun HTML d'utilisateur accepté |
| Fichiers | type lu dans les octets ; PNG, JPEG, GIF et WebP seulement, donc aucun SVG |
| Images privées | servies seulement si un contenu public les montre |
| Données au repos | fichier `data/blog.facile` chiffré avec `MEMORY_ENCRYPTION_KEY` |
| Sauvegardes | chiffrées, avec un manifeste SHA-256 |
| Journal d'audit | compte, méthode, chemin et statut ; jamais le contenu |
| Journal de sécurité | les accès refusés (`401`, `403`), avec les mêmes champs |
| Liens reçus par e-mail | jetons dérivés d'une clé secrète, masqués dans les journaux ; ouvrir un lien ne suffit pas, il faut valider |
| Compte SMTP | dans `/etc/blog.env`, jamais sur la ligne de commande ni dans les journaux |
| File d'envoi | protégée par `MAIL_WORKER_TOKEN` ; le texte d'un message est effacé après l'envoi ou l'abandon |
| Processus | utilisateur système `blog`, clés dans `/etc/blog.env` |

## Ce qui n'est pas couvert

- Pas de codes de récupération pour le deuxième facteur : un administrateur doit le désactiver.
- Le manifeste des sauvegardes détecte une archive abîmée. Il ne prouve pas qui l'a écrite.
- Pas d'analyse automatique des vulnérabilités dans la CI.
- Pas de système d'extensions : aucun code tiers n'est exécuté.
