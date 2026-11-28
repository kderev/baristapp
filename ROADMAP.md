# Feuille de route — BaristApp

Ce document présente le découpage incrémental du développement de **BaristApp** (`baristapp`) et l'état réel d'avancement de chaque phase.

---

## Étape 0 — Analyse, Architecture & Fondations *(en cours)*
- Analyse de l'environnement et de la chaîne d'outils.
- Architecture technique complète (`ARCHITECTURE.md`).
- Modèle de menace et exigences de sécurité (`SECURITY.md`).
- Conventions projet et guide agents (`AGENTS.md`).
- Identité visuelle originale (logo SVG vectoriel, palette, typographie).
- Fichiers de base du dépôt (`.gitignore`, `.dockerignore`, `.env.example`, `CHANGELOG.md`, `CONTRIBUTING.md`).

---

## Phase 1 — MVP fonctionnel (`v0.1.0`)
Objectif : une application utilisable quotidiennement sur iPhone et ordinateur, auto-hébergeable via Docker Compose, sans aucune dépendance IA.

### Sous-étape 1A — Backend, Base de données & Tests API
- Configuration FastAPI, SQLite WAL, migrations Alembic.
- Authentification sécurisée (bootstrap premier compte admin, Argon2id, sessions `HttpOnly`, CSRF, rate-limit).
- API Profil & Onboarding personnalisé.
- API Matériel (machines, moulins, accessoires) avec archivage non destructif.
- API Bibliothèque de cafés & Paquets/Lots (statuts, favoris, stock, rachat de lots).
- API Téléversement d'images sécurisé (Pillow, strip EXIF, contrôle propriétaire).
- API Journal d'extraction (calculs ratio, débit moyen, coût estimé, déduction stock, snapshots matériel/café, duplication, filtres).
- API Évaluation gustative (mode simple + avancé + arômes).
- API Dashboard « Aujourd'hui » fondé exclusivement sur les données réelles.
- Suite de tests Pytest (calculs, sécurité, permissions inter-utilisateurs, persistance, cas limites).

### Sous-étape 1B — Frontend, Design System & PWA
- Socle React + TypeScript + Vite + Tailwind CSS v4 + i18n (FR / EN) + thèmes (Clair / Sombre / Système).
- Navigation responsive : barre inférieure mobile (5 entrées, safe-area iPhone) + sidebar desktop.
- Écrans Authentification & Onboarding progressif (4 profils, étapes facultatives).
- Dashboard « Aujourd'hui » (salutation, café actif, photo, stock, fraîcheur, dernière/meilleure extraction, actions rapides).
- Bibliothèque de cafés (vues grille/liste, recherche, filtres, tri, fiche café + lots + historique des extractions).
- Gestion du matériel (machines, moulins, accessoires, changement sans altération d'historique).
- Journal d'extraction (modes Rapide, Avancé, Reproduction) + pré-remplissage intelligent.
- Chronomètre d'extraction intégré (plein écran, conventions de démarrage, calcul par horodatages hors-ligne, WakeLock, haptique, son optionnel).
- Évaluation gustative + Roue aromatique interactive originale (12 familles, intensités).
- Paramètres utilisateur (profil, langue, thème, compte, export basique ou gestion session).
- PWA installable (`manifest.webmanifest`, icônes iOS/Android, `sw.js`, page hors-ligne).
- Tests unitaires Vitest.

### Sous-étape 1C — Docker, Tests E2E Playwright & Validation MVP
- `Dockerfile` multi-stage (`linux/arm64` & `linux/amd64`), `compose.yaml`, healthcheck, non-root.
- Tests End-to-End Playwright (Desktop + iPhone 15 Pro) avec inspection visuelle des captures.
- Vérification démarrage/redémarrage Docker et persistance du volume `/app/data`.
- Documentation complète d'installation locale, Raspberry Pi / Dockge et sauvegarde.

---

## Phase 2 — Intelligence et Dial-in (`v0.2.0`)
- Moteur de recommandations barista déterministe (100 % sans IA, explication structurée, une variable à la fois, respect du matériel).
- Module Dial-in intelligent par paquet (session suivie, comparaison visuelle des itérations, recette de référence).
- Couche fournisseurs IA optionnelle (OpenAI, Anthropic, Google Gemini, OpenRouter, Ollama LAN, API compatible OpenAI) avec chiffrement des clés, test de connexion, limites de consommation et désactivation totale.
- Coach IA conversationnel ancré sur les données réelles de l'utilisateur (distinction faits / hypothèses / données manquantes / recommandation).
- Scan intelligent des paquets de café (photo / OCR / multimodal optionnel avec consentement explicite et formulaire de validation).

---

## Phase 3 — Progression personnelle (`v0.3.0`)
- Statistiques avancées (graphiques Recharts, consommation, dépenses, évolution mouture/notes, bilans mensuels & Wrapped annuel).
- Profil gustatif personnel (graphique radar, préférences transparentes avec taille d'échantillon).
- Gestion avancée des stocks (ajustements manuels, purges, estimation jours/tasses restants).
- Carnet de recettes (bibliothèque de base + recettes personnelles + mode préparation guidée avec chronomètre).
- Barista Academy (parcours Débutant, Intermédiaire, Avancé, quiz, exercices, liens avec les défauts gustatifs observés).
- Carnet d'entretien du matériel (opérations, échéances par temps/nombre d'extractions, procédures génériques sûres).
- Moteur de découverte de nouveaux cafés (recommandations d'origines/procédés expliquées + liste d'envies).

---

## Phase 4 — Mobilité et intégrations (`v0.4.0`)
- Mode hors-ligne complet via IndexedDB (enregistrement d'extractions hors-ligne, file de synchronisation, résolution de conflits, indicateur clair).
- Notifications configurables (internes, Web Push, ntfy, webhooks) + documentation des limites iOS.
- Import / Export complet (CSV cafés/extractions, JSON recettes, sauvegarde/restauration complète d'instance).
- Intégration Home Assistant (webhooks authentifiés, capteurs/statuts).
- Étude et support ciblé de balances Bluetooth compatibles (avec documentation des limites Safari iOS).
- Partage volontaire de recettes entre utilisateurs.

---

## Phase 5 — Version stable (`v1.0.0`)
- Audit sécurité complet, accessibilité WCAG AA, benchmarks sur Raspberry Pi.
- Couverture de tests consolidée (Pytest, Vitest, Playwright, migrations, sauvegarde/restauration).
- Workflows GitHub Actions multi-arch (ARM64/AMD64) et publication GHCR (uniquement sur autorisation explicite).
- Documentation finale complète et captures d'écran réelles.
