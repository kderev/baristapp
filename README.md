# BaristApp

*« Votre café, sublimé. »* — *« Brew better. Taste more. »*

**BaristApp** (`baristapp`) est une application personnelle et auto-hébergée dédiée au café de spécialité. Elle accompagne les amateurs de café — du débutant au barista expérimenté — pour enregistrer leurs extractions, gérer leur bibliothèque de cafés et leurs lots, suivre leur matériel et affiner leurs réglages au quotidien.

> **Version actuelle : `v0.1.0` (Phase 1 — MVP fonctionnel)**
> 100 % fonctionnelle sans clé API ni abonnement. Un seul conteneur Docker léger, compatible ARM64 (Raspberry Pi 4/5) et AMD64.

---

## Fonctionnalités disponibles (`v0.1.0`)

- **Authentification sécurisée** : aucun compte par défaut, création du premier compte administrateur au démarrage, mots de passe Argon2id, sessions `HttpOnly` + protection CSRF, suppression complète du compte.
- **Onboarding personnalisé** : profil barista (Débutant, Amateur, Passionné, Barista expérimenté), matériel initial et préférences gustatives (chaque étape est facultative et modifiable).
- **Dashboard « Aujourd'hui »** : café du moment, photo du paquet, fraîcheur (`J+N`), stock estimé, dernière/meilleure/référence extraction et repères fondés exclusivement sur vos données réelles.
- **Bibliothèque personnelle de cafés & paquets/lots** : distinction entre fiche café et paquets achetés (rachat sans perte d'historique), recherche, filtres, favoris, vues grille/liste, photos sanitizées (suppression EXIF).
- **Gestion du matériel** : machines, moulins (avec historique des réglages propre à chaque moulin, sans comparaison arbitraire entre moulins) et accessoires. Changer ou supprimer un matériel n'altère jamais l'historique d'extractions.
- **Journal d'extraction** : modes Rapide, Avancé et Reproduction, pré-remplissage intelligent, données partielles acceptées, calculs automatiques (ratio, débit moyen, coût estimé par tasse), déduction/réconciliation automatique du stock et comparaison côte à côte.
- **Chronomètre d'extraction intégré** : mode plein écran, conventions de départ (activation pompe, première goutte, fin de préinfusion, personnalisé), calcul par horodatages résistant à la mise en arrière-plan Safari iOS, WakeLock, haptique et signal sonore facultatif.
- **Évaluation gustative & Roue aromatique interactive** : notation /10, distinction acidité/amertume agréable vs désagréable, sensation en bouche et roue aromatique SVG originale à 12 familles avec intensités.
- **Bilingue FR / EN & Thèmes Clair / Sombre / Automatique**.
- **Progressive Web App (PWA)** : installable sur iPhone (Safari) et Android, prise en charge des zones sécurisées (`safe-area-inset`).

---

## Démarrage rapide (Docker Compose)

```bash
# 1. Cloner le dépôt
git clone https://github.com/kderev/baristapp.git
cd baristapp

# 2. Copier et configurer les variables d'environnement
cp .env.example .env
# Générer une clé secrète forte et la placer dans BARISTAPP_SECRET_KEY :
python3 -c "import secrets; print(secrets.token_urlsafe(48))"

# 3. Créer le dossier de données persistantes et lancer BaristApp
mkdir -p data
docker compose up -d --build
```

Ouvrez ensuite : **`http://<adresse-du-serveur>:8096`**

> **Note sur les images publiques** : aucune image publique GHCR n'est encore publiée à ce stade ; la construction se fait localement depuis les sources via `docker compose up -d --build`.

---

## Architecture & Stack

- **Conteneur unique non-root (`UID 1000`)** : pas de serveur Node.js en production, pas de PostgreSQL ni de Redis requis.
- **Backend** : Python 3.12, FastAPI, SQLAlchemy 2.0, SQLite en mode `WAL`, Alembic, Pillow, Argon2id.
- **Frontend** : React 19, TypeScript, Vite, Tailwind CSS v4, TanStack Query, Lucide Icons, PWA.
- **Persistance** : volume unique `/app/data` (base SQLite + images uploadées).

---

## Documentation

- [Guide d'installation (Local, Docker, Raspberry Pi / Dockge, HTTPS & PWA iPhone)](docs/INSTALLATION.md)
- [Architecture & Modèle de données](ARCHITECTURE.md)
- [Sécurité & Modèle de menace](SECURITY.md)
- [Documentation API REST](docs/API.md)
- [Sauvegarde, Restauration & Retour arrière](docs/BACKUP_RESTORE.md)
- [Dépannage](docs/TROUBLESHOOTING.md)
- [Feuille de route (Phases 1 → 5)](ROADMAP.md)
- [Changelog](CHANGELOG.md)

---

## Commandes de développement & tests

```bash
# Backend (Pytest + Ruff)
cd backend && .venv/bin/pytest -v && .venv/bin/ruff check app tests

# Frontend (TypeScript + Vitest + Build)
cd frontend && npm run typecheck && npm test && npm run build

# Lancer Backend + Frontend en dev local
./scripts/dev.sh
```

---

## Licence

Licence MIT proposée (à confirmer avant publication open source).