# Plan d'implémentation

Une tâche est terminée quand ses tests passent en CI. « Écrit » veut dire : code et tests rédigés, et exécutés par la CI.

## Phases 1 à 3, première tranche

| Tâche | Fichiers | Dépend de | Interface publique | Validation | État |
|---|---|---|---|---|---|
| Erreurs normalisées | `crates/blog-errors/src/lib.ry` | rien | `reponse(statut message)` | format `{error: {code message request_id}}` | écrit |
| Identifiants typés | `crates/blog-identifiers/src/lib.ry` | rien | `blog_id`, `article_id` | un texte qui n'est pas un UUID est refusé | écrit |
| Rôles et règles contextuelles | `crates/blog-permissions/domain/rules/roles.ry` | rien | `autorise?`, `peut_modifier?` | tests par rôle | écrit |
| Multi-blogs | `crates/blog-tenancy/` | permissions | `creer`, `lister`, `exiger`, `inviter` | tests d'isolation | écrit |
| Articles, versions, publication | `crates/blog-content/` | permissions ; dépôt des blogs reçu en paramètre | `creer`, `modifier`, `publier`, `programmer`, `restaurer` | conflit de révision, restauration | écrit |
| API v1 | `crates/blog-api/src/routes.ry` | tenancy, content | `api(depots)` | `tests/api`, `tests/security` | partiel |
| Pages publiques | `interfaces/public/pages.ry` | content | `accueil`, `blog`, `billet` | brouillon invisible, HTML échappé | partiel |

`blog-content` et `blog-tenancy` ne s'importent pas : `app.ry` leur donne leurs dépôts.

## Suite, dans l'ordre

| Tâche | Fichiers à créer | Dépend de | Validation |
|---|---|---|---|
| Connexion JSON, codes de récupération | dépôt Facile, `src/auth` | rien | tests de force brute et de révocation |
| Journal d'audit (écrit ; restent les journaux d'application et de sécurité séparés) | `crates/blog-audit/` | identifiants | `tests/api/administration_test.ry` : le contenu envoyé n'est pas journalisé |
| Pages, catégories, tags (écrit) | `crates/blog-pages/`, `blog-categories/`, `blog-tags/`, `blog-application/src/classement.ry`, `blog-database-nuage/src/classement.ry` | content, permissions | `tests/api/classement_test.ry` : isolation par blog |
| Éditeur visuel (écrit ; reste l'édition collaborative) | `client/editeur.ry`, `assets/editeur.js`, `interfaces/administration/studio.ry` | content | `tests/unit/editeur_test.ry`, `tests/integration/studio_test.ry` |
| Médias (écrit ; restent les dossiers et les variantes) | `crates/blog-media/`, `blog-storage/` ; `blog-images/` à créer | content, permissions | `tests/api/medias_test.ry` : SVG et types falsifiés refusés |
| Thèmes (quatre thèmes écrits ; constructeur de pages écrit dans `client/constructeur.ry` ; restent l'installation de thèmes et les modèles) | `crates/blog-themes/`, `themes/` | tenancy | `tests/api/themes_test.ry` : un thème inconnu est refusé |
| Communauté (commentaires, réactions, favoris, abonnements, signalements, notifications internes et par e-mail écrits ; reste l'édition collaborative) | `crates/blog-comments/`, `blog-community/` | content, permissions | `tests/api/communaute_test.ry`, `tests/integration/commentaires_test.ry` |
| Recherche et SEO (écrit ; restent les traductions) | `crates/blog-search/`, `blog-seo/`, `blog-redirects/` | content | `tests/integration/recherche_test.ry`, `tests/integration/seo_test.ry` |
| Statistiques de visites (écrit) | `crates/blog-analytics/` | content, permissions | `tests/integration/statistiques_test.ry` |
| E-mails et newsletter (écrit) | `crates/blog-mail/`, `blog-identity/`, `blog-newsletter/`, `scripts/blog-worker` | tenancy, notifications | `tests/integration/courriels_test.ry` sans SMTP, `tests/end_to_end/courriels.py` avec un faux serveur SMTP |
| Monétisation | `crates/blog-monetization/`, `blog-payments/` | tenancy | un contenu payant reste fermé sans droit d'accès |
| Extensions | `crates/blog-extensions/` | isolation de processus | une extension ne dépasse pas ses permissions |
| Installation, sauvegarde, restauration, mise à jour (écrit) | `scripts/install.sh`, `scripts/blog`, `scripts/blog.service` | rien | étape d'installation de la CI |
| Exploitation, suite | `blog-worker`, supervision, sauvegarde incrémentale, export d'un blog | modules précédents | restauration d'un seul blog |
| Version 1.0 | documentation, audits | tout | les 18 critères du cahier des charges |

### Interfaces publiques cibles

Ce tableau est la cible de départ. Pour un module marqué « écrit » plus haut, le code fait foi : ses noms peuvent différer. `depots` porte les dépôts de données et `moi` l'identifiant de l'utilisateur ; chaque fonction renvoie `Ok(...)` ou `Err({status error})`.

| Module | Interface |
|---|---|
| FACILE, comptes | vérifier un mot de passe, ouvrir une session, créer et consommer un code de récupération ; noms à fixer dans le dépôt Facile |
| `blog-audit` | `noter(depots evenement)`, `lister(depots moi curseur taille)` |
| `blog-pages` | `creer`, `modifier`, `publier`, `supprimer` |
| `blog-categories`, `blog-tags` | `creer`, `renommer`, `supprimer`, `classer(depots moi article_id ids)` |
| `blog-editor` | `component` (îlot), `depuis_markdown(texte)`, `vers_markdown(document)` |
| `blog-storage` | `ecrire(cle fichier)`, `lire(cle)`, `supprimer(cle)` |
| `blog-media` | `ajouter(depots moi blog_id fichier)`, `lister`, `modifier`, `supprimer` |
| `blog-images` | `variantes(depots media_id formats)` |
| `blog-themes` | `valider(manifeste)`, `installer`, `activer`, `configurer` |
| `blog-comments` | `commenter`, `repondre`, `moderer`, `signaler` |
| `blog-search` | `indexer(contenu)`, `retirer(id)`, `chercher(blog_id texte filtres)` |
| `blog-seo` | `metadonnees(contenu)`, `sitemap(blog_id)`, `robots(blog_id)` |
| `blog-newsletter` | `inscrire`, `confirmer`, `desinscrire`, `programmer` |
| `blog-analytics` | `enregistrer(evenement)`, `resumer(blog_id periode)` |
| `blog-monetization` | `creer_offre`, `acces?(moi article_id)` |
| `blog-extensions` | `valider(manifeste)`, `installer`, `activer`, `desactiver`, `emettre(evenement)` |
| `blog-backup` | `creer`, `verifier(manifeste)`, `restaurer(manifeste blog_id)` |
| `blog-cli` | les commandes `blog ...` du cahier des charges |

Le formatage (`rythme fmt --check`) rejoindra la CI une fois les fichiers passés dans `rythme fmt`.
