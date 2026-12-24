# Spécification de BLOG

**Create. Publish. Own.** — Ultimate Self-Hosted Blogging Platform.

Ce document résume le cahier des charges et les décisions prises depuis. L'avancement est dans [ROADMAP.md](ROADMAP.md).

## Décisions

| Élément | Décision |
|---|---|
| Langage | RYTHME |
| Framework | FACILE, seul : interfaces, transport HTTP, routage, API REST, WebSocket |
| Données | base intégrée à FACILE, derrière les adaptateurs `adapters/facile` |
| Architecture | monolithe modulaire |
| API | REST sous `/api/v1`, WebSocket sous `/ws/v1` |
| Identifiants | UUID, sauf les comptes, dont FACILE fixe l'identifiant entier |
| Stockage, cache, recherche | locaux |
| Hébergement | Linux, sans service externe obligatoire |

## Règles

- Chaque droit est vérifié côté serveur, dans les services.
- Un contenu hors du périmètre d'un compte répond `404`.
- Un module ne lit pas les tables d'un autre : il reçoit ses dépôts de données en paramètre.
- Aucun HTML d'utilisateur n'est affiché tel quel.

## Critères d'acceptation de la version 1.0

« Oui » : exercé par la CI. « Partiel » : une partie manque, voir la feuille de route.

| Critère | État |
|---|---|
| Installation complète sur un serveur Linux | oui |
| Fonctionnement sans service SaaS obligatoire | oui |
| Intégration de RYTHME et FACILE | oui |
| Utilisation de FACILE pour le transport HTTP | oui |
| Persistance via FACILE (à la place de NUAGE) | oui |
| Plusieurs blogs indépendants | oui |
| Comptes et permissions | oui |
| Éditeur visuel et Markdown | partiel : jamais essayé dans un navigateur |
| Publication et programmation | oui |
| Médias et thèmes | partiel |
| SEO et rendu serveur | oui |
| Recherche et commentaires | oui |
| Sauvegarde et restauration testées | oui |
| API documentée et versionnée | partiel |
| Audit de sécurité | non |
| Tests automatisés | partiel |
| Documentation complète | partiel |
| Mise à jour et retour arrière | oui |
