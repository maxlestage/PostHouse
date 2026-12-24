# API de BLOG, version 1

Toutes les routes sont sous `/api/v1`. Les corps sont en JSON, sauf l'envoi d'un média (`multipart/form-data`). Un champ inconnu est refusé.

`POST /auth/register` (`email`, `name`, `password`) crée un compte, sans ouvrir de session.

L'API utilise la session ouverte par la page `/login`. Un blog dont vous n'êtes pas membre répond `404`, comme s'il n'existait pas.

## Erreurs

```json
{"error": {"code": "ARTICLE_NOT_FOUND", "message": "Article introuvable.", "request_id": "uuid"}}
```

## Pagination

Les listes d'articles et de commentaires acceptent `?limit=` (1 à 100, 20 par défaut) et `?cursor=`. La réponse est `{items, next_cursor}` ; donnez `next_cursor` à la requête suivante.

## Blogs et membres

| Méthode | Route | Corps |
|---|---|---|
| GET | `/blogs` | |
| POST | `/blogs` | `name`, `slug`, `description` facultatif |
| GET | `/blogs/{id}` | |
| PATCH | `/blogs/{id}` | `name`, `slug`, `description`, `status` (`active`, `archived`) |
| DELETE | `/blogs/{id}` | propriétaire seulement |
| GET | `/blogs/{id}/members` | |
| POST | `/blogs/{id}/members` | `email`, `role` |
| PATCH | `/blogs/{id}/members/{user}` | `role` |
| DELETE | `/blogs/{id}/members/{user}` | |
| GET | `/blogs/{id}/theme` | |
| PATCH | `/blogs/{id}/theme` | `theme`, `color` |

Rôles : `admin`, `editor`, `author`, `reader`. Le rôle `owner` ne se donne pas et ne se retire pas.

## Articles

| Méthode | Route | Corps |
|---|---|---|
| GET | `/blogs/{id}/articles` | |
| POST | `/blogs/{id}/articles` | `title`, `slug` et `document` facultatifs |
| GET | `/articles/{id}` | |
| PATCH | `/articles/{id}` | `revision`, puis `title`, `slug`, `document` |
| DELETE | `/articles/{id}` | |
| POST | `/articles/{id}/publish` | |
| POST | `/articles/{id}/unpublish` | |
| POST | `/articles/{id}/submit` | envoie un brouillon en relecture (`review`) et prévient les éditeurs |
| POST | `/articles/{id}/return` | remet en brouillon un article en relecture |
| POST | `/articles/{id}/schedule` | `publish_at`, avec son fuseau |
| GET | `/articles/{id}/versions` | |
| POST | `/articles/{id}/restore` | `version` |

`revision` est celle que vous avez lue. Si l'article a changé depuis, la réponse est `409 REVISION_CONFLICT`.

## Catégories, tags et pages

`{sorte}` vaut `categories` ou `tags`.

| Méthode | Route | Corps |
|---|---|---|
| GET, POST | `/blogs/{id}/{sorte}` | `name` |
| PATCH, DELETE | `/{sorte}/{id}` | `name` |
| PATCH | `/articles/{id}/{sorte}` | `ids`, la liste complète |
| GET, POST | `/blogs/{id}/pages` | `title`, `slug` et `document` facultatifs |
| GET, PATCH, DELETE | `/pages/{id}` | `title`, `slug`, `document` |
| POST | `/pages/{id}/publish`, `/pages/{id}/unpublish` | |

## Médias et redirections

| Méthode | Route | Corps |
|---|---|---|
| GET | `/blogs/{id}/media` | |
| POST | `/blogs/{id}/media` | formulaire : un fichier de 5 Mo au plus, `alt` facultatif |
| GET, DELETE | `/media/{id}` | |
| PATCH | `/media/{id}` | `name`, `alt` |
| GET | `/media/{id}/download` | |
| GET | `/blogs/{id}/redirects` | |
| POST | `/blogs/{id}/redirects` | `source` (l'ancienne adresse, sans `/`), `target`, `code` (`301` par défaut, ou `302`) |
| DELETE | `/redirects/{id}` | |

Images acceptées : PNG, JPEG, GIF et WebP, reconnues à leur contenu. Un média utilisé par un contenu ne se supprime pas (`409 MEDIA_IN_USE`).

## Communauté

| Méthode | Route | Corps |
|---|---|---|
| GET | `/articles/{id}/comments` | |
| POST | `/articles/{id}/comments` | `content`, `parent_id` facultatif |
| PATCH | `/comments/{id}` | `content` |
| DELETE | `/comments/{id}` | |
| POST | `/comments/{id}/moderate` | `status` (`approved`, `rejected`) |
| POST | `/comments/{id}/report` | `reason`, une fois par compte |
| GET | `/blogs/{id}/reports` | pour qui modère le blog |
| GET | `/notifications` | |
| POST | `/notifications/{id}/read` | |
| POST | `/articles/{id}/reactions` | `type` (`like`, `love`, `insightful`) |
| DELETE | `/articles/{id}/reactions` | |
| POST, DELETE | `/articles/{id}/bookmark` | |
| POST, DELETE | `/users/{id}/follow` | |

## Prévu au cahier des charges, absent de cette version

- Les autres routes `/auth/*` : la connexion et le mot de passe oublié passent par les pages de FACILE.
- `/admin/system/jobs`, `/admin/system/backups` et `/admin/system/restore` : les sauvegardes passent par la commande `blog backup`, qui arrête le serveur.
- `POST /media/{id}/variants`.
- Les canaux WebSocket `/ws/v1/editor`, `/ws/v1/admin/events` et `/ws/v1/jobs`.

## Administration

Pour les administrateurs de l'installation seulement.

| Méthode | Route | Réponse |
|---|---|---|
| GET | `/admin/dashboard` | nombre de comptes, blogs, articles, commentaires |
| GET | `/admin/statistics` | nombre de visites, réactions, signalements |
| GET | `/admin/system/health` | le serveur et la base répondent ; `GET /health`, hors de l'API, donne le type de base |
| GET | `/admin/security` | les 100 derniers accès refusés (`401`, `403`) |
| GET | `/admin/audit` | les 100 dernières écritures : compte, méthode, chemin, statut |

## E-mails et newsletter

| Méthode | Route | Corps |
|---|---|---|
| GET | `/admin/mail` | administrateurs : envoi configuré ou non, compteurs, 50 derniers messages |
| GET, POST | `/blogs/{id}/newsletter/lists` | `name` |
| GET, POST | `/blogs/{id}/newsletter/templates` | `name`, `subject`, `body` |
| GET | `/blogs/{id}/newsletter/campaigns` | |
| GET | `/newsletter/lists/{id}/subscribers` | |
| PATCH | `/newsletter/lists/{id}/subscribers` | `email`, `segment` |
| POST | `/newsletter/lists/{id}/campaigns` | `subject`, `body`, `segment` facultatif |
| POST | `/newsletter/campaigns/{id}/send` | |
| POST | `/newsletter/campaigns/{id}/schedule` | `send_at`, avec son fuseau |
| GET | `/newsletter/campaigns/{id}/statistics` | en attente, transmis, en échec |

Sans SMTP, les messages restent en attente dans la file. Une campagne sans abonné confirmé répond `422 NO_SUBSCRIBERS`. Un modèle est un texte à recopier dans une campagne.

`/mail/next` et `/mail/{id}/result` sont réservées à `blog-worker`.

## Webhooks

**Pas encore utilisables** : aucun service ne transmet les envois. La création répond donc `409 WEBHOOKS_NOT_CONFIGURED`. Les routes sont réservées à qui peut modifier le blog.

| Méthode | Route | Corps |
|---|---|---|
| GET | `/blogs/{id}/webhooks` | |
| POST | `/blogs/{id}/webhooks` | `url` (en `https`), `events` ; la réponse donne `secret`, une seule fois |
| DELETE | `/webhooks/{id}` | |
| GET | `/webhooks/{id}/deliveries` | les 50 derniers envois |

Événements prévus : `article.published`, `article.unpublished`, `article.scheduled`, `article.deleted`, `comment.created`.

## Notifications en direct

`/ws/v1/notifications` (hors de `/api/v1`) envoie `{id, type, payload}` à chaque notification du compte connecté. Un visiteur est déconnecté avec le code `4401`.

## Export et import

| Méthode | Route | Corps |
|---|---|---|
| GET | `/blogs/{id}/export` | |
| POST | `/blogs/import` | `slug`, `export` (le document exporté) |
| POST | `/blogs/import/ghost` | `slug`, `name`, `export` (l'objet JSON de Ghost) |
| POST | `/blogs/import/wordpress` | `slug`, `name`, `export` (le texte XML de WordPress) |

Depuis Ghost et WordPress, seuls les titres et les textes sont repris, avec les catégories, les tags, les dates et l'état. Les liens, la mise en forme et les images ne le sont pas.

L'export contient le blog, ses catégories, ses tags, ses pages et ses articles. Il ne contient ni les fichiers des images, ni les commentaires, ni l'historique des versions. L'import crée un nouveau blog ; ses blocs image sont gardés, sans leur média.

## OpenAPI

`GET /api/openapi.json` (hors de `/api/v1`) donne la liste des routes au format OpenAPI 3.1.

## Sections d'une page

En plus des blocs d'un article, le document d'une page accepte trois sections. Chacune a un `id`.

| `type` | Champs |
|---|---|
| `hero` | `content` (titre), `text` |
| `testimonial` | `content`, `author` |
| `recent_articles` | `content` (titre) |

## Conditions de publication

`GET` et `PATCH /blogs/{id}/publication-rules` lisent et remplacent `rules`, la liste de ce qu'un article doit remplir pour être publié ou programmé. Elle est vide par défaut.

| Règle | Exige |
|---|---|
| `content` | au moins un bloc rempli |
| `image_alt` | un texte alternatif pour chaque image |
| `category` | au moins une catégorie |
| `review` | un passage en relecture |

Sinon, la réponse est `422 PUBLICATION_RULES`.

## Comparer deux versions

`GET /articles/{id}/compare?from=1&to=2` donne `title_changed`, et les identifiants des blocs `added`, `removed` et `changed`.
