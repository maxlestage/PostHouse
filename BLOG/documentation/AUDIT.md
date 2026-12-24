# Phase 0 : audit de l'écosystème

Audit fait par lecture des dépôts Facile, Rythme et Nuage (branche `master`). Rien n'a été exécuté.
« Code » : le fichier source a été lu. « Doc » : la capacité est documentée par le projet, son code reste à relire.

## Constats sur les dépôts

- `PostHouse` ne contenait qu'un `README.md`. Le FACILE de référence est le dépôt `Facile`.
- Le dépôt `BLOG` n'est pas accessible depuis cette mission : le monorepo est dans `PostHouse/BLOG/`, sans lien avec le reste du dépôt, pour être déplacé tel quel.

## Décision : FACILE est le seul framework

FACILE porte le transport HTTP, le routage, l'API REST et les WebSocket, avec son propre moteur (`Facile/crates/facile/src/server/mod.rs`). BLOG n'embarque aucun autre framework HTTP. Le critère de la version 1.0 est « Utilisation de FACILE pour le transport HTTP ».

## Versions minimales

| Technologie | Version lue | Source |
|---|---|---|
| RYTHME | 4.0.2 (commit `39116c2`, celui que FACILE fixe) | `Rythme/Cargo.toml`, `Facile/Cargo.lock` |
| FACILE | 0.8.1 | `Facile/Cargo.toml` |
| NUAGE | 0.4.11 (FACILE fixe le commit `9f8ee07`) | `Nuage/Cargo.toml`, `Facile/crates/facile/Cargo.toml` |

## Capacités

| Besoin | État | Source |
|---|---|---|
| Moteur HTTP, un worker par cœur | présent, propre à FACILE | Code : `Facile/crates/facile/src/server/mod.rs` |
| NUAGE embarqué dans un dossier | présent | Code : fonctionnalité `nuage` de `Facile/crates/facile/Cargo.toml` |
| Routes, groupes, rendu serveur, SEO de page | présent | Doc : `routes.md`, `views.md` |
| Modèles, transactions, migrations | présent | Doc : `orm.md` |
| Îlots WebAssembly, IndexedDB | présent | Doc : `islands.md` |
| WebSocket authentifiés | présent | Doc : `websocket.md` |
| Argon2id, TOTP, sessions sur le serveur | présent | Doc : `authentication.md` |
| Fichiers reçus, limites de taille | présent | Doc : `requests.md` |
| OpenAPI | présent | Doc : `operations.md` |
| HMAC, SHA-256 | présent | Doc : `reference.md`, `llms-full.txt` |

## Manques

| Besoin | Constat | Où l'ajouter |
|---|---|---|
| Connexion en JSON (`/api/v1/auth/login`) | aucune fonction `auth.*` documentée ne vérifie un mot de passe | FACILE |
| Codes de récupération MFA | non documentés | FACILE |
| Identifiants UUID des comptes | `auth.users` a un `id` entier | FACILE |
| SMTP | aucune fonction ni socket TCP dans la liste de RYTHME | adaptateur BLOG : `scripts/blog-worker` transmet la file avec `curl` |
| Tâches périodiques | aucune fonction documentée | programme RYTHME lancé par systemd |
| Lancement de processus, isolation d'extensions | aucune fonction documentée | RYTHME |
| Vérification de signature asymétrique | seul HMAC est documenté | RYTHME |
| Redimensionnement d'images | aucune fonction documentée | FACILE |
| Sauvegarde à chaud du dossier NUAGE | copie serveur arrêté seulement (`nuage.md`) | serveur NUAGE, ou export applicatif |
| `mw.idempotency` avec des cookies | les clés sont liées à `Authorization` et `X-Api-Key`, pas au cookie : non utilisé ici pour ne pas mêler deux comptes | FACILE |

## Contrats retenus

- Le métier reçoit ses dépôts de données en paramètre ; seuls les dossiers `adapters/facile` appellent `db`. BLOG n'utilise plus NUAGE, que cet audit décrit : les données sont dans la base intégrée à FACILE.
- Les refus sont des valeurs `Err({status error})` ; `error` est un code stable que `blog-errors` met en forme.
- Un blog ou un article hors du périmètre de l'utilisateur répond `404`, comme s'il n'existait pas.
