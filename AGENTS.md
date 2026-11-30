# AGENTS.md — Conventions de développement BaristApp

Ce fichier résume les règles techniques, métier et qualité à respecter dans tout le dépôt **BaristApp**.

## 1. Identité et nommage
- Identité commerciale dans l'UI et la documentation : **BaristApp** (slogan FR : *« Votre café, sublimé. »*, EN : *« Brew better. Taste more. »*).
- Identifiants techniques (dépôt, conteneur Docker, base, packages, variables) : **`baristapp`** (préfixe env : `BARISTAPP_`).
- Port interne du conteneur : `8080`. Port externe suggéré dans `compose.yaml` : `8096`.

## 2. Règles métier café de spécialité
- Ne jamais imposer un ratio `1:2` ou une durée `25–30 s` comme une règle absolue.
- Ne jamais inventer un rendement d'extraction (EY%) sans mesure TDS réelle.
- Ne jamais inventer les caractéristiques techniques d'une machine, d'un moulin ou d'une procédure fabricant.
- Ne jamais supposer que les réglages numériques de deux moulins différents sont comparables.
- Toujours distinguer un **café** (`coffees`) d'un **paquet / lot** (`coffee_bags`).
- Préserver intégralement l'historique d'extractions lors de la modification ou suppression d'un matériel ou d'un café (snapshots + clés étrangères `SET NULL`).
- Toujours gérer les données partielles : aucune division par zéro si `dose_g` ou `duration_s` est nul ou absent.
- Ne jamais afficher de recommandation ou statistique fictive lorsque l'utilisateur n'a pas encore de données.

## 3. Qualité, UI et honnêteté fonctionnelle
- Aucun bouton décoratif ou non fonctionnel : toute fonctionnalité de phase ultérieure doit être clairement identifiée comme non encore disponible ou absente de la navigation active.
- Aucune donnée fictive dans l'application (réservée uniquement aux tests automatisés).
- Mobile-first : vérifier chaque écran sur viewport iPhone (`393×852`) avec prise en charge `safe-area-inset` et sur desktop (`1440×900`).
- Bilingue FR / EN dès la Phase 1 : toute chaîne visible dans l'interface passe par i18n.
- Thèmes clair, sombre et automatique via variables CSS sémantiques.
- Notes de version obligatoires à chaque mise à jour : incrémenter la version (`backend/app/core/config.py`, `backend/app/__init__.py`, `backend/pyproject.toml`, `frontend/package.json`, `compose.yaml`, `frontend/src/i18n/*.json`) et ajouter une entrée éditoriale bilingue FR/EN en tête de `frontend/src/data/releases.ts` (date, version, titre et points clés lisibles — jamais de log git/terminal brut) afin que la modale **Nouveautés** s'affiche une seule fois par version après la mise à jour, puis documenter dans `CHANGELOG.md`.

## 4. Sécurité
- Authentification obligatoire, aucun compte par défaut, mots de passe Argon2id, cookies `HttpOnly` + CSRF.
- Filtrage systématique par `user_id` sur toutes les requêtes API.
- Re-encodage Pillow des images uploadées (suppression EXIF), taille max 5 Mo.
- Conteneur Docker non-root (`UID 1000`), volume persistant unique `/app/data`.

## 5. Commandes de référence (mises à jour au fil des phases)
- Backend tests : `cd backend && pytest`
- Frontend tests : `cd frontend && npm test`
- E2E Playwright : `npx playwright test`
- Docker local : `docker compose up -d --build`
