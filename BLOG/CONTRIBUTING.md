# Contribuer

1. Installez `rythme`, puis `rythme install facile`.
2. Dans ce dossier : `facile dev`.
3. Avant d'envoyer : `facile check .` et `facile test .`.

## Règles

- FACILE est le seul framework HTTP. La CI refuse les autres.
- Les droits se vérifient dans un service, jamais seulement dans une page ou une route.
- Seuls les dossiers `adapters/` touchent aux données ou aux fichiers.
- Toute route qui prend un identifiant a un test d'accès depuis un autre compte.
- N'utilisez une fonction de FACILE ou de RYTHME qu'après l'avoir trouvée dans son code ou sa documentation.
- Mettez à jour `API.md` et `CHANGELOG.md` avec le code.
