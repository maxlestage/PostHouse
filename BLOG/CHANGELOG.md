# Journal des versions

## 0.1.0-dev (non publiée)

Développement en cours : aucune version n'a encore été publiée.

### Ajouté

- Blogs multiples, membres et rôles, isolation par blog.
- Articles : brouillons, publication, programmation, versions, restauration, conflits entre onglets.
- Pages personnalisées, catégories et tags.
- Studio et éditeur par blocs, avec sauvegarde automatique, historique et images.
- Images : dépôt, droits, usages.
- E-mails par SMTP configurable : vérification d'adresse, mot de passe oublié, notifications. Sans SMTP, le site marche et les messages restent en attente.
- Newsletter : listes, inscription confirmée, segments, modèles, campagnes, programmation, désinscription, statistiques.
- Conditions de publication, choisies pour chaque blog.
- Recommandations d'articles proches, et journal de sécurité des accès refusés.
- Relecture : un auteur soumet son brouillon, un éditeur le publie ou le renvoie.
- `install.sh` met aussi à jour Rythme et Facile, et `blog rollback` rétablit les versions d'avant.
- Comparaison de deux versions d'un article.
- Les données sont gardées par la base intégrée à FACILE, dans un fichier chiffré, et non plus par NUAGE. L'installation refuse de remplacer un site dont les données sont encore dans NUAGE. Un redémarrage du serveur ferme désormais les sessions.
- Inscription par l'API : `POST /api/v1/auth/register`.
- Publication des pages publiques sur GitHub Pages, à partir des blogs du dossier `contenus/`.
- Page Archives, et liens vers les pages, les catégories et les tags sur la page d'un blog.
- Constructeur visuel de pages dans le studio, avec aperçu.
- Sections de page : bannière, témoignage, articles récents.
- Description OpenAPI de l'API et état du système pour les administrateurs.
- Quatre thèmes et une palette de couleurs, choisis pour chaque blog.
- Export d'un blog en JSON, et import dans un nouveau blog.
- Import des textes de Ghost et de WordPress.
- Journal d'audit et routes d'administration.
- Notifications en direct par WebSocket.
- Notifications internes et signalement des commentaires.
- Commentaires modérés, réactions, favoris et abonnements.
- Statistiques de visites sans donnée personnelle.
- Recherche locale, plans de site, flux Atom, fil d'Ariane et redirections.
- API REST sous `/api/v1`.
- Installation avec systemd, sauvegarde chiffrée, restauration et retour arrière.
