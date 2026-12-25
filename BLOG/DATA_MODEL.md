# Modèle de données

Les tables sont déclarées dans les dossiers `adapters/facile/` des modules et gardées par la base intégrée à FACILE, dans le fichier chiffré `data/blog.facile`. Chaque ligne a un `id` UUID et les dates `created_at` et `updated_at`. La table `users`, tenue par FACILE, a un `id` entier.

```mermaid
erDiagram
    USERS ||--o{ BLOGS : possede
    USERS ||--o{ BLOG_MEMBERS : rejoint
    BLOGS ||--o{ BLOG_MEMBERS : contient
    BLOGS ||--o{ ARTICLES : publie
    BLOGS ||--o{ PAGES : contient
    BLOGS ||--o{ MEDIA : range
    BLOGS ||--o{ CATEGORIES : definit
    BLOGS ||--o{ TAGS : definit
    BLOGS ||--o{ REDIRECTS : definit
    BLOGS ||--o| BLOG_THEMES : choisit
    BLOGS ||--o| BLOG_SETTINGS : regle
    ARTICLES ||--o{ ARTICLE_CONTENTS : a
    ARTICLES ||--o{ ARTICLE_VERSIONS : garde
    ARTICLES ||--o{ COMMENTS : recoit
    ARTICLES }o--o{ CATEGORIES : article_categories
    ARTICLES }o--o{ TAGS : article_tags
    MEDIA ||--o{ MEDIA_USAGE : sert
    COMMENTS ||--o{ REPORTS : recoit
    USERS ||--o{ NOTIFICATIONS : recoit
```

## Tables

| Table | Champs | Unique |
|---|---|---|
| `blogs` | `owner_id`, `name`, `slug`, `description`, `status` | `slug` |
| `blog_members` | `blog_id`, `user_id`, `role_id` | blog et compte |
| `blog_themes` | `blog_id`, `theme_id`, `configuration` | blog |
| `blog_settings` | `blog_id`, `settings` | blog |
| `articles` | `blog_id`, `author_id`, `title`, `slug`, `status`, `revision`, `publish_at`, `deleted_at` | blog et adresse |
| `article_contents` | `article_id`, `format`, `content` | article et format |
| `article_versions` | `article_id`, `author_id`, `version`, `snapshot` | article et version |
| `pages` | `blog_id`, `title`, `slug`, `status`, `content` | blog et adresse |
| `categories`, `tags` | `blog_id`, `name`, `slug` | blog et adresse |
| `article_categories` | `article_id`, `category_id` | les deux |
| `article_tags` | `article_id`, `tag_id` | les deux |
| `media` | `blog_id`, `owner_id`, `name`, `alt`, `storage_key`, `mime_type`, `size` | |
| `media_usage` | `media_id`, `resource_type`, `resource_id` | les trois |
| `comments` | `article_id`, `author_id`, `parent_id`, `content`, `status` | |
| `reports` | `blog_id`, `reporter_id`, `target_id`, `reason` | compte et commentaire |
| `reactions` | `article_id`, `user_id`, `type` | article et compte |
| `bookmarks` | `user_id`, `article_id` | les deux |
| `follows` | `follower_id`, `followed_id` | les deux |
| `notifications` | `user_id`, `type`, `payload`, `read_at` | |
| `outgoing_emails` | `recipient`, `kind`, `subject`, `body`, `unsubscribe_url`, `campaign_id`, `status`, `expires_at`, `attempts`, `next_at` | |
| `email_addresses` | `user_id`, `email`, `token_hash`, `expires_at`, `verified_at`, `muted` | |
| `newsletter_lists` | `blog_id`, `name` | blog et nom |
| `newsletter_subscribers` | `list_id`, `email`, `status`, `segment`, `token`, `consent_at`, `consent_text` | liste et adresse |
| `newsletter_templates` | `blog_id`, `name`, `subject`, `body` | blog et nom |
| `newsletter_campaigns` | `list_id`, `subject`, `body`, `segment`, `status`, `send_at` | |
| `webhooks` | `blog_id`, `url`, `events`, `secret` | |
| `webhook_deliveries` | `webhook_id`, `event`, `payload`, `status`, `attempts`, `next_at` | |
| `redirects` | `blog_id`, `source`, `target`, `code` | blog et source |
| `analytics_events` | `blog_id`, `article_id`, `event_type`, `occurred_at` | |
| `audit_logs`, `security_logs` | `actor_id`, `method`, `path`, `status` | |

## Écarts avec le cahier des charges

- Les sessions et le deuxième facteur sont tenus par FACILE : pas de `user_sessions` ni de `user_mfa`.
- Les rôles sont une liste fixe dans le code : pas de `roles`, `permissions`, `role_permissions` ni `user_roles`.
- Un article programmé devient public à son heure sans tâche de fond : pas de `publication_jobs`.
- Pas encore créées : `user_profiles`, `blog_domains`, `media_variants`, `media_folders`, les tables de paiement, et les autres entités de la section 7.3 (sauf `audit_logs` et `redirects`).
