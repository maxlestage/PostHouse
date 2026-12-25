# BLOG

**Create. Publish. Own.**

Ultimate Self-Hosted Blogging Platform, écrite en RYTHME avec FACILE.

État : en construction. Voir l'[audit de l'écosystème](documentation/AUDIT.md) et le [plan d'implémentation](documentation/IMPLEMENTATION_PLAN.md).

Pour installer BLOG sur un serveur, ou publier une copie statique sur GitHub Pages, voir [DEPLOYMENT.md](DEPLOYMENT.md). Les changements sont dans [CHANGELOG.md](CHANGELOG.md).

## Lancer

Avec `rythme` et `facile` installés, dans ce dossier :

    facile dev
    facile test .

Les données sont gardées par FACILE dans `data/blog.facile`. En production, donnez `APP_KEY` (32 octets ou plus) et `MEMORY_ENCRYPTION_KEY`.
