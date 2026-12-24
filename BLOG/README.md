# BLOG

**Create. Publish. Own.**

Ultimate Self-Hosted Blogging Platform, écrite en RYTHME avec FACILE et NUAGE.

État : en construction. Voir l'[audit de l'écosystème](documentation/AUDIT.md), dont le point bloquant sur PAQUETS, et le [plan d'implémentation](documentation/IMPLEMENTATION_PLAN.md).

Pour installer BLOG sur un serveur, voir [DEPLOYMENT.md](DEPLOYMENT.md). Les changements sont dans [CHANGELOG.md](CHANGELOG.md).

## Lancer

Avec `rythme` et `facile` installés, dans ce dossier :

    facile dev
    facile test .

Les données sont gardées par NUAGE dans `data/`. En production, donnez `APP_KEY` (32 octets ou plus) et `NUAGE_ENCRYPTION_KEY`.
