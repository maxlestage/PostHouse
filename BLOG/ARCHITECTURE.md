# Architecture

BLOG est un seul programme FACILE, écrit en RYTHME. `app.ry` assemble les modules : lui seul connaît leurs adaptateurs.

```mermaid
flowchart TD
    N["Navigateurs et clients de l'API"] --> F["FACILE : HTTP, WebSocket, sessions, rendu"]
    F --> I["interfaces/ : site public, studio"]
    F --> A["crates/blog-api : /api/v1"]
    I --> S["Services : droits et règles"]
    A --> S
    S --> D["Dépôts reçus en paramètre"]
    D --> B["Base de FACILE : data/blog.facile"]
    D --> M["Fichiers : media/"]
```

## Couches

| Couche | Où | Rôle |
|---|---|---|
| Entrées | `interfaces/`, `crates/blog-api/` | lire la requête, vérifier sa forme, répondre |
| Services | `application/services/` | droits, cas d'utilisation |
| Règles | `domain/rules/` | calculs sans accès aux données |
| Adaptateurs | `adapters/facile/`, `adapters/local/` | seuls à appeler `db` ou les fichiers |

Un module n'a que les dossiers dont il se sert.

## Conventions

- Un refus est une valeur `Err({status error})`. `blog-errors` en fait la réponse JSON.
- Les fonctions d'un dépôt n'ont pas le nom de celles d'un service : RYTHME lit `depot.f(x)` comme `f(depot x)` quand `f` existe dans le fichier.
- L'éditeur est un îlot WebAssembly de FACILE, dans `client/`.

## Permissions

```mermaid
flowchart LR
    C["Compte"] --> R["Rôle dans ce blog"]
    R --> P["Permission"]
    P --> E["État de la ressource"]
    E --> O["Autorisé"]
    C -. "pas membre" .-> X["404"]
```

Les rôles et leurs permissions sont dans `crates/blog-permissions/domain/rules/roles.ry`.
