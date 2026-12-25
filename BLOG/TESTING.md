# Tests

    facile check .
    facile test .

| Dossier | Contenu |
|---|---|
| `tests/unit/` | fonctions de l'éditeur |
| `tests/api/` | routes, droits, refus |
| `tests/integration/` | pages rendues, recherche, SEO, studio, statistiques |
| `tests/security/` | accès croisés entre blogs, requêtes d'un autre site |
| `tests/end_to_end/` | du premier blog aux statistiques |

Des règles sont aussi testées dans leur propre fichier, avec `test "..."`.

La CI fait en plus, sur une machine Linux :

1. un contrôle que FACILE est le seul framework HTTP du code ;
2. un démarrage réel avec un fichier de données chiffré ;
3. l'envoi des e-mails à un faux serveur SMTP local (`python3 tests/end_to_end/courriels.py`) : message mis en attente sans SMTP puis envoyé, vérification, mot de passe oublié, notification, newsletter, désinscription, adresse refusée ;
4. une installation, une sauvegarde, une restauration après effacement des données, une mise à jour et un retour arrière.

Le workflow `pages.yml` construit aussi le site statique à chaque envoi, puis suit tous ses liens, ses styles et ses images sous le chemin du dépôt.

## Ce qui n'est pas testé

- L'envoi par un vrai service SMTP, avec chiffrement et mot de passe.
- L'éditeur et le glisser-déposer dans un vrai navigateur.
- Une conversation WebSocket complète : seules les règles d'accès le sont.
- La charge et les budgets de performance.
- L'accessibilité WCAG 2.2 AA.
- L'architecture ARM64.
