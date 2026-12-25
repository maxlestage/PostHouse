# Feuille de route

L'ordre est celui du cahier des charges. Le détail des tâches est dans le [plan d'implémentation](documentation/IMPLEMENTATION_PLAN.md).

| Phase | Fait | Reste |
|---|---|---|
| 0. Écosystème | audit, FACILE retenu comme seul framework | |
| 1. Fondations | erreurs, identifiants, base intégrée à FACILE, journaux d'audit et de sécurité ; le journal d'application est celui de systemd | |
| 2. FACILE | routes, rendu, sessions, CSRF, comptes | connexion en JSON (`/auth`) |
| 3. CMS | blogs, articles, pages, catégories, tags, éditeur, versions et leur comparaison, programmation, relecture, conditions de publication | |
| 4. Présentation | images, quatre thèmes, constructeur visuel avec trois sections | autres sections, variantes d'images, installation de thèmes, domaines |
| 5. Communauté | commentaires, modération, signalements, réactions, favoris, abonnements, notifications internes et par e-mail | édition collaborative |
| 6. Découverte | recherche, sitemap, flux, archives, redirections, recommandations | traductions |
| 7. Professionnel | statistiques, export, import BLOG, Ghost et WordPress, newsletter | paiements, webhooks, extensions |
| 8. Exploitation | installation, sauvegarde, restauration, mise à jour, retour arrière, copie statique pour GitHub Pages | tâches de fond, supervision, sauvegarde incrémentale, audits, charge |
| 9. Version 1.0 | | tous les critères de [SPECIFICATION.md](SPECIFICATION.md) |

## Ce qui demande une évolution de RYTHME ou de FACILE

- Vérification d'un mot de passe depuis le code : `POST /api/v1/auth/login`.
- Processus isolés et signatures asymétriques : extensions.
- Redimensionnement d'images : variantes.

La CI installe la version publiée de FACILE : une évolution doit donc être publiée avant que BLOG puisse s'en servir.
