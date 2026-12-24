# Déployer BLOG

Il faut un Linux avec systemd, `curl`, `openssl` et un accès root. L'installation télécharge Rythme et Facile ; ensuite, aucun service externe n'est nécessaire.

## Installer

```sh
sudo APP_URL=https://blog.example.com PORT=3000 bash scripts/install.sh
```

- Le code va dans `/opt/blog`, les données dans `/opt/blog/data` et `/opt/blog/media`.
- Le service tourne sous l'utilisateur `blog`, qui n'écrit que dans ses données.
- Les clés sont dans `/etc/blog.env`, lisible par root seul. **Gardez-en une copie ailleurs** : sans elles, ni les données ni les sauvegardes ne sont lisibles.
- Pour HTTPS, ajoutez `TLS_CERT` et `TLS_KEY` à `/etc/blog.env`, ou placez un proxy devant le port.

## Sauvegarder et restaurer

```sh
sudo blog backup create
sudo blog backup list
sudo blog backup verify <nom>
sudo blog backup restore <nom>
```

La sauvegarde est complète : base et médias pris ensemble, avec un manifeste SHA-256, le tout chiffré. **Le site s'arrête pendant la copie**, car un dossier NUAGE ne se copie que serveur arrêté.

| Réglage dans `/etc/blog.env` | Effet |
|---|---|
| `BLOG_BACKUPS` | le dossier des sauvegardes (`/opt/blog/backups`) : préférez un autre disque |
| `BLOG_BACKUP_KEEP` | combien en garder (7) |

La restauration contrôle l'archive avant de toucher aux données. Celles qu'elle remplace restent dans `/opt/blog/avant-restauration-<date>`.

## Mettre à jour et revenir en arrière

Lancez `scripts/install.sh` depuis les sources de la nouvelle version : les données, les clés et les réglages restent. Sauvegardez avant.

Le script installe aussi les dernières versions publiées de Rythme et de Facile. Relancez-le pour les mettre à jour, même si BLOG n'a pas changé. `sudo blog diagnostics` affiche les versions en service.

`sudo blog rollback` rétablit le code précédent, avec son Rythme et son Facile, sans toucher aux données. Si la nouvelle version avait changé les tables, restaurez aussi la sauvegarde faite avant la mise à jour.
