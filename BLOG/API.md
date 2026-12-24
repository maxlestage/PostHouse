# API de BLOG, version 1

Toutes les routes sont sous `/api/v1`. Les corps sont en JSON, sauf l'envoi d'un média (`multipart/form-data`). Un champ inconnu est refusé.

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

- `/auth/*` : la connexion passe par les pages de FACILE.
- `/admin/*`.
- `POST /media/{id}/variants`.
- Les canaux WebSocket `/ws/v1/*`.

## Export et import

| Méthode | Route | Corps |
|---|---|---|
| GET | `/blogs/{id}/export` | |
| POST | `/blogs/import` | `slug`, `export` (le document exporté) |

L'export contient le blog, ses catégories, ses tags, ses pages et ses articles. Il ne contient ni les fichiers des images, ni les commentaires, ni l'historique des versions. L'import crée un nouveau blog ; ses blocs image sont gardés, sans leur média.
