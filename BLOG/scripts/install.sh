#!/usr/bin/env bash
# Installe BLOG sur un Linux avec systemd, ou le met à jour : relancer ce
# script garde les données, les clés et les réglages.
set -euo pipefail

[ "$(id -u)" = 0 ] || { echo "Lancez ce script avec sudo." >&2; exit 1; }
source="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cible=/opt/blog
maison=/var/lib/blog
[ "$source" != "$cible" ] || { echo "Lancez ce script depuis les sources de la nouvelle version." >&2; exit 1; }

# Les données d'avant étaient gardées par NUAGE : ne pas ouvrir un blog vide à leur place.
if [ -f "$cible/data/nuage.db" ] && [ ! -f "$cible/data/blog.facile" ]; then
  echo "$cible/data contient des données NUAGE, que cette version ne lit pas. Rien n'a été changé." >&2
  exit 1
fi

id blog > /dev/null 2>&1 || useradd --system --home-dir "$maison" --shell /usr/sbin/nologin blog
install -d -o blog -g blog -m 750 "$maison"
install -d -m 755 "$cible"

# Chaque installation prend les versions publiées de Rythme et de Facile,
# dans un dossier neuf. Un échec ici ne touche pas au site en place.
outils="$maison/outils"
nouveaux="$outils/$(date -u +%Y%m%dT%H%M%SZ)"
install -d -o blog -g blog -m 750 "$outils" "$nouveaux"
trap 'rm -rf "$nouveaux"' ERR
runuser -u blog -- env HOME="$nouveaux" bash -c '
  set -euo pipefail
  cd "$HOME"
  curl -fsSL https://pub-557c67d3ac8344c8a14acaf22f106562.r2.dev/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
  rythme install facile
  facile version'
trap - ERR

if [ ! -f /etc/blog.env ]; then
  (
    umask 077
    {
      echo "PORT=${PORT:-3000}"
      echo "APP_URL=${APP_URL:-http://localhost:${PORT:-3000}}"
      echo "APP_KEY=$(openssl rand -hex 32)"
      echo "MEMORY_ENCRYPTION_KEY=$(openssl rand -hex 32)"
      echo "BLOG_BACKUP_KEY=$(openssl rand -hex 32)"
    } > /etc/blog.env
  )
  echo "Clés écrites dans /etc/blog.env : gardez-en une copie ailleurs."
fi

# La clé du fichier de données, ajoutée aussi aux anciennes installations.
if ! grep -q '^MEMORY_ENCRYPTION_KEY=' /etc/blog.env; then
  echo "MEMORY_ENCRYPTION_KEY=$(openssl rand -hex 32)" >> /etc/blog.env
fi

# Le jeton entre BLOG et son service d'envoi, ajouté aussi aux anciennes installations.
if ! grep -q '^MAIL_WORKER_TOKEN=' /etc/blog.env; then
  echo "MAIL_WORKER_TOKEN=$(openssl rand -hex 32)" >> /etc/blog.env
fi

donnees=(--exclude=./data --exclude=./media --exclude=./backups --exclude='./avant-restauration-*' --exclude='./.restauration.*' --exclude=./.env)
if [ -f "$cible/app.ry" ]; then
  systemctl stop blog || true
  tar -czf "$maison/version-precedente.tar.gz" "${donnees[@]}" -C "$cible" .
fi
if [ -L "$outils/actuel" ]; then
  ln -sfn "$(readlink "$outils/actuel")" "$outils/precedent"
fi
ln -sfn "$nouveaux" "$outils/actuel"
tar -cf - "${donnees[@]}" -C "$source" . | tar -xf - --no-same-owner -C "$cible"
chmod 755 "$cible" "$cible/scripts/blog" "$cible/scripts/blog-worker"
install -d -o blog -g blog -m 750 "$cible/data" "$cible/media"
install -d -m 700 "$cible/backups"

install -m 644 "$cible/scripts/blog.service" /etc/systemd/system/blog.service
install -m 644 "$cible/scripts/blog-worker.service" /etc/systemd/system/blog-worker.service
ln -sf "$cible/scripts/blog" /usr/local/bin/blog
systemctl daemon-reload
systemctl enable --quiet blog blog-worker
systemctl restart blog
/usr/local/bin/blog status
# Seuls restent les outils en service et ceux du retour arrière.
find "$outils" -mindepth 1 -maxdepth 1 -type d | while read -r dossier; do
  if [ "$dossier" != "$(readlink "$outils/actuel")" ] && [ "$dossier" != "$(readlink "$outils/precedent" || true)" ]; then
    rm -rf "$dossier"
  fi
done
echo "BLOG est installé."
