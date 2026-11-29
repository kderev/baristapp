# Guide d'installation — BaristApp

Ce guide détaille l'installation de **BaristApp** en développement local, via Docker Compose, et sur un **Raspberry Pi 4/5** administré avec **Dockge**.

---

## 1. Prérequis

- Docker Engine 24+ et Docker Compose v2+.
- Architecture supportée : `linux/arm64` (Raspberry Pi 4/5, Apple Silicon) et `linux/amd64`.
- Port réseau libre : `8096` par défaut (modifiable via `BARISTAPP_PORT`).

---

## 2. Installation via Docker Compose (depuis les sources)

```bash
git clone https://github.com/kderev/baristapp.git
cd baristapp

# Créer le fichier .env
cp .env.example .env

# Générer une clé secrète robuste
SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(48))")
sed -i.bak "s|change-me-generate-a-long-random-secret-key|$SECRET|" .env && rm -f .env.bak

# Créer le dossier de données persistantes (UID 1000)
mkdir -p data

# Construire et démarrer le conteneur
docker compose up -d --build

# Vérifier la santé du service
curl -fsS http://127.0.0.1:8096/api/v1/health
```

---

## 3. Déploiement sur Raspberry Pi 5 avec Dockge

### Étape 1 — Cloner le dépôt sur le Raspberry Pi
Dans votre répertoire de stacks Dockge (par exemple `/opt/stacks/baristapp`) :

```bash
mkdir -p /opt/stacks/baristapp
git clone https://github.com/kderev/baristapp.git /opt/stacks/baristapp
cd /opt/stacks/baristapp
mkdir -p data
sudo chown -R 1000:1000 data
```

### Étape 2 — Créer la stack dans Dockge
1. Ouvrez **Dockge** puis cliquez sur **+ Compose** (ou ouvrez la stack `baristapp` détectée dans `/opt/stacks/baristapp`).
2. Vérifiez le contenu de `compose.yaml` :

```yaml
services:
  baristapp:
    build:
      context: .
      dockerfile: Dockerfile
    image: baristapp:1.0.0
    container_name: baristapp
    user: "${BARISTAPP_UID:-1000}:${BARISTAPP_GID:-1000}"
    restart: unless-stopped
    ports:
      - "${BARISTAPP_PORT:-8096}:8080"
    volumes:
      - ./data:/app/data
    environment:
      - TZ=${TZ:-Europe/Paris}
      - BARISTAPP_DATA_DIR=/app/data
      - BARISTAPP_STATIC_DIR=/app/static
      - BARISTAPP_SECRET_KEY=${BARISTAPP_SECRET_KEY}
      - BARISTAPP_COOKIE_SECURE=${BARISTAPP_COOKIE_SECURE:-false}
      - BARISTAPP_ALLOW_REGISTRATION=false
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
```

3. Dans la section **`.env`** de Dockge, définissez :

```env
TZ=Europe/Paris
BARISTAPP_SECRET_KEY=<collez-votre-cle-generee-de-48-octets>
# Mettre à true si vous accédez à BaristApp en HTTPS via reverse proxy (recommandé)
BARISTAPP_COOKIE_SECURE=false
```

4. Cliquez sur **Deploy** (Dockge construira l'image ARM64 localement puis démarrera le conteneur).

> **Mise à jour en 1 clic dans Dockge (sans compilation locale)** : utilisez directement `compose.ghcr.yaml` avec `image: ghcr.io/kderev/baristapp:latest` (construit automatiquement pour `linux/arm64` et `linux/amd64` par GitHub Actions). Le bouton **Update** de Dockge téléchargera alors la nouvelle version en quelques secondes.
> *(Note : sur GitHub → Packages → `baristapp` → Package settings, passez le package en **Public** si vous ne souhaitez pas faire de `docker login ghcr.io`.)*

### Sauvegardes automatiques intégrées
BaristApp exécute automatiquement une sauvegarde SQLite WAL à chaud toutes les 24 h dans `/app/data/backups/` (rotation sur 7 archives par défaut, réglable via `BARISTAPP_AUTO_BACKUP_ENABLED` et `BARISTAPP_BACKUP_RETENTION_COUNT`), téléchargeable directement depuis **Paramètres → Sauvegardes automatiques**.

---

## 4. Reverse Proxy HTTPS & Installation PWA sur iPhone

Pour utiliser pleinement la PWA (Service Worker, WakeLock, cookies `Secure`) sur iPhone 15 Pro :

1. Placez BaristApp derrière votre reverse proxy HTTPS (Caddy, Traefik, Nginx Proxy Manager) pointant vers `http://<ip-du-nas>:8096`.
2. Passez `BARISTAPP_COOKIE_SECURE=true` dans `.env` puis redémarrez le conteneur.
3. Sur votre iPhone, ouvrez l'URL HTTPS dans **Safari** :
   - Touchez le bouton **Partager** (icône carré + flèche vers le haut).
   - Sélectionnez **« Sur l'écran d'accueil »**.
   - Validez **Ajouter** : BaristApp se lance désormais en plein écran sans barre d'adresse.

---

## 5. Développement local (sans Docker)

```bash
# Backend
cd backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cd ..

# Frontend
cd frontend
npm install
cd ..

# Lancer Backend (:8080) + Frontend (:5173)
./scripts/dev.sh
```
