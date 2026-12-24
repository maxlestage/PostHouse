# Plan d'implémentation

Une tâche est terminée quand ses tests passent en CI. « Écrit » veut dire : code et tests rédigés, à valider par la CI.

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
| Moteur HTTP PAQUETS dans FACILE | dépôt Facile, `src/server` | accès à PAQUETS | la suite de tests de FACILE passe sur PAQUETS |
| Connexion JSON, codes de récupération | dépôt Facile, `src/auth` | rien | tests de force brute et de révocation |
| Journaux et audit | `crates/blog-audit/` | identifiants | aucun secret dans une ligne de journal |
| Pages, catégories, tags (écrit, à valider par la CI) | `crates/blog-pages/`, `blog-categories/`, `blog-tags/`, `blog-application/src/classement.ry`, `blog-database-nuage/src/classement.ry` | content, permissions | `tests/api/classement_test.ry` : isolation par blog |
| Éditeur visuel | `interfaces/editor/`, `crates/blog-editor/` | content | sauvegarde automatique, conflit entre onglets |
| Médias | `crates/blog-media/`, `blog-storage/`, `blog-images/` | tenancy | SVG et types falsifiés refusés |
| Thèmes et constructeur | `crates/blog-themes/`, `themes/` | content | un thème invalide n'est pas activé |
| Communauté | `crates/blog-comments/` et voisins | content | modération, signalements |
| Recherche et SEO | `crates/blog-search/`, `blog-seo/` | content | aucun contenu privé trouvé |
| Newsletter, analytics, monétisation | crates du même nom | SMTP dans l'écosystème | désinscription, consentement |
| Extensions | `crates/blog-extensions/` | isolation de processus | une extension ne dépasse pas ses permissions |
| Exploitation | `blogd`, `blog-worker`, `blog-cli`, `blog-backup` | modules précédents | installation, sauvegarde puis restauration |
| Version 1.0 | documentation, audits | tout | les 18 critères du cahier des charges |

### Interfaces publiques cibles

Ces fonctions n'existent pas encore. `depots` porte les dépôts de données et `moi` l'identifiant de l'utilisateur ; chaque fonction renvoie `Ok(...)` ou `Err({status error})`.

| Module | Interface |
|---|---|
| FACILE, moteur HTTP | inchangée pour les applications : seul `src/server` est remplacé |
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
