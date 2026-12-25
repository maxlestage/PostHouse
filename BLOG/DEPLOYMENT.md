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

## Activer les e-mails

BLOG marche sans service d'e-mail. Les messages restent alors en attente, ce que disent la page **E-mails** du studio et le journal. Ils partiront quand l'envoi sera configuré, sauf les liens périmés : une heure pour un mot de passe, un jour pour une vérification d'adresse.

Pour activer l'envoi, ajoutez ces lignes à `/etc/blog.env`, puis lancez `sudo blog restart` :

```sh
SMTP_URL=smtp://mail.example.com:587
SMTP_FROM=blog@example.com
SMTP_USER=blog@example.com
SMTP_PASSWORD='mot de passe'
```

| Réglage | Effet |
|---|---|
| `SMTP_URL` | `smtp://` (chiffré par STARTTLS) ou `smtps://` (chiffré dès la connexion) |
| `SMTP_FROM` | l'adresse d'expédition, seule, sans nom |
| `SMTP_USER`, `SMTP_PASSWORD` | le compte, si le serveur en demande un |
| `SMTP_INSECURE=1` | envoie sans chiffrement : pour un relais sur la même machine seulement |
| `MAIL_PER_MINUTE` | la limite d'envoi (30 par minute) |

N'importe quel serveur SMTP convient. `install.sh` crée aussi `MAIL_WORKER_TOKEN`, qui protège la file d'envoi et les liens : ne le partagez pas.

Le service `blog-worker` transmet les messages. Un échec passager est réessayé, cinq essais en tout. Une adresse refusée pour de bon pendant l'envoi ne reçoit plus de newsletter. Les rebonds qui arrivent plus tard, par e-mail, ne sont pas lus.

Pour que vos messages n'arrivent pas en indésirables, publiez les enregistrements DNS SPF, DKIM et DMARC que donne votre service SMTP. C'est lui qui signe avec DKIM : BLOG ne signe pas.

## Sauvegarder et restaurer

```sh
sudo blog backup create
sudo blog backup list
sudo blog backup verify <nom>
sudo blog backup restore <nom>
```

La sauvegarde est complète : base et médias pris ensemble, avec un manifeste SHA-256, le tout chiffré. **Le site s'arrête pendant la copie**, car le fichier de données ne se copie que serveur arrêté.

Chaque arrêt du serveur ferme les sessions : après une sauvegarde, une mise à jour ou un redémarrage, il faut se reconnecter. Les comptes et les contenus restent. Un seul serveur BLOG doit ouvrir `data/blog.facile` à la fois.

| Réglage dans `/etc/blog.env` | Effet |
|---|---|
| `BLOG_BACKUPS` | le dossier des sauvegardes (`/opt/blog/backups`) : préférez un autre disque |
| `BLOG_BACKUP_KEEP` | combien en garder (7) |

La restauration contrôle l'archive avant de toucher aux données. Celles qu'elle remplace restent dans `/opt/blog/avant-restauration-<date>`.

## Publier sur GitHub Pages

GitHub Pages ne sert que des fichiers. Le workflow `.github/workflows/pages.yml` y publie donc une copie statique des pages publiques, faite à partir des blogs du dossier `contenus/`.

1. Une seule fois : dans le dépôt GitHub, **Settings → Pages → Source**, choisissez **GitHub Actions**.
2. Écrivez vos blogs dans `contenus/`, un fichier JSON par blog, au format d'export de BLOG (`GET /api/v1/blogs/{id}/export`). `contenus/journal.json` sert d'exemple.
3. Chaque mise à jour de la branche `master` publie le site à l'adresse `https://<compte>.github.io/<dépôt>/`. Le bouton **Run workflow** le publie aussi à la demande.

**Un export contient aussi les brouillons.** Dans un dépôt public, tout le monde peut les lire : retirez-les du fichier avant de l'envoyer. Un test échoue s'il en reste, mais le fichier est alors déjà sur GitHub.

Les images vont dans `contenus/images/` et se citent en Markdown : `![Description](/images/photo.jpg)`.

Pour un domaine personnalisé, ou un dépôt nommé `<compte>.github.io`, donnez l'adresse du site dans la variable de dépôt `SITE_URL` (**Settings → Secrets and variables → Actions → Variables**).

### Ce que la copie n'a pas

- La recherche, les comptes, le studio, l'API, les notifications et l'inscription aux newsletters : ils demandent un serveur.
- Les commentaires : ils portent les noms de vos lecteurs.
- Les redirections des anciennes adresses et les statistiques de visites.
- Un article programmé paraît à la publication qui suit son heure, pas à l'heure dite.

### Copier un BLOG déjà installé

`SOURCE=https://blog.example.com SITE=https://moi.github.io/depot SORTIE=dist rythme scripts/exporter.ry` visite ce BLOG comme un lecteur sans compte et écrit ses pages dans `dist/`. Le dossier ne doit pas exister : un article retiré depuis y resterait. Téléchargez ensuite les fichiers listés dans `dist/ressources.txt` (styles et images), comme le fait le workflow.

## Mettre à jour et revenir en arrière

Lancez `scripts/install.sh` depuis les sources de la nouvelle version : les données, les clés et les réglages restent. Sauvegardez avant.

Le script installe aussi les dernières versions publiées de Rythme et de Facile. Relancez-le pour les mettre à jour, même si BLOG n'a pas changé. `sudo blog diagnostics` affiche les versions en service.

`sudo blog rollback` rétablit le code précédent, avec son Rythme et son Facile, sans toucher aux données. Si la nouvelle version avait changé les tables, restaurez aussi la sauvegarde faite avant la mise à jour.
