# Guide développeur — BaristApp

Ce guide résume l'architecture, les conventions et le workflow de développement pour contribuer à **BaristApp** (`baristapp`).

---

## 1. Structure du dépôt

```text
baristapp/
├── backend/                  # FastAPI + SQLAlchemy 2.0 + SQLite WAL + Alembic
│   ├── alembic/              # Migrations de schéma SQLite
│   ├── app/
│   │   ├── api/v1/           # Routeurs REST (/api/v1/*)
│   │   ├── core/             # Config, DB, sécurité, crypto Fernet, uploads Pillow
│   │   ├── models/           # Modèles SQLAlchemy 2.0
│   │   ├── schemas/          # Schémas Pydantic v2
│   │   └── services/         # Logique métier (règles barista, coach, stats, academy, discovery)
│   └── tests/                # Suite Pytest (API, règles, sécurité, portabilité)
├── frontend/                 # React 19 + TypeScript + Vite 6 + Tailwind CSS v4
│   ├── public/               # PWA manifest, Service Worker, icônes, offline.html
│   ├── src/
│   │   ├── app/              # Providers (Auth, Theme, OfflineSync)
│   │   ├── components/       # UI primitives, AppShell, ExtractionTimer, AromaWheel
│   │   ├── features/         # Pages par domaine (today, coffees, extractions, dial_in, coach, stats...)
│   │   ├── i18n/             # Dictionnaires FR / EN
│   │   └── lib/              # Client API, types, calculs, IndexedDB offlineDb
│   └── tests/                # Tests unitaires Vitest
├── e2e/                      # Tests End-to-End & visuels Playwright
├── docs/                     # Documentation complète
├── scripts/                  # dev.sh, backup.sh
├── Dockerfile                # Build multi-stage non-root (ARM64 & AMD64)
└── compose.yaml              # Déploiement Docker Compose / Dockge
```

---

## 2. Prérequis & démarrage local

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

# Lancer Backend (http://127.0.0.1:8080) + Frontend (http://127.0.0.1:5173)
./scripts/dev.sh
```

---

## 3. Migrations de base de données (Alembic)

Les migrations sont exécutées automatiquement au démarrage du conteneur (`alembic upgrade head`). Pour ajouter une migration après modification d'un modèle SQLAlchemy :

```bash
cd backend
.venv/bin/alembic revision --autogenerate -m "describe_change"
.venv/bin/alembic upgrade head
```

**Attention SQLite** : toujours utiliser `render_as_batch=True` (déjà configuré dans `alembic/env.py`) et préserver `PRAGMA foreign_keys=ON`.

---

## 4. Pyramide de tests & qualité

```bash
# 1. Backend lint & tests
cd backend && .venv/bin/ruff check app tests && .venv/bin/pytest -v

# 2. Frontend types, tests unitaires & build production
cd frontend && npm run typecheck && npm test && npm run build

# 3. Validation Docker & Playwright E2E (Desktop 1440x900 + iPhone 15 Pro 393x852)
mkdir -p data
BARISTAPP_UID=$(id -u) BARISTAPP_GID=$(id -g) docker compose up -d --build
python3 e2e/test_mvp_e2e.py
```

---

## 5. Règles non négociables (voir `AGENTS.md`)

1. **Sécurité** : toute route privée filtre systématiquement par `user_id` ; jamais de secret exposé dans les réponses API, logs ou exports ; protection anti-SSRF sur toute URL sortante ; re-encodage Pillow sans EXIF pour tout upload.
2. **Métier café** : jamais de dogme (`1:2`, `25–30 s`), jamais d'EY% inventé sans TDS, jamais de comparaison numérique entre deux moulins différents, historique préservé par snapshots + `SET NULL`.
3. **Honnêteté fonctionnelle** : aucun bouton décoratif, aucune donnée fictive en production, bilingue FR/EN et thèmes clair/sombre respectés.
