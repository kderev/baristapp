# Feuille de route — BaristApp

Ce document reflète l'état réel d'avancement de **BaristApp** (`baristapp`).

---

## Étape 0 — Analyse, Architecture & Fondations *(Terminée)*
- Architecture technique complète (`ARCHITECTURE.md`), modèle de menace (`SECURITY.md`), conventions (`AGENTS.md`), identité visuelle originale (`docs/brand/logo.svg`).

## Phase 1 — MVP fonctionnel (`v0.1.0`) *(Terminée)*
- Backend FastAPI + SQLite WAL + Alembic, auth Argon2id + cookies `HttpOnly` + CSRF, onboarding, matériel, cafés & paquets/lots séparés, uploads Pillow sans EXIF, journal d'extraction avec snapshots, évaluation gustative & roue aromatique SVG, chronomètre plein écran horodaté, PWA iOS/Android, Docker non-root ARM64/AMD64, tests Pytest, Vitest & Playwright.

## Phase 2 — Intelligence & Dial-in (`v0.2.0`) *(Terminée)*
- Moteur de recommandations barista déterministe 100 % sans IA (`barista_rules.py`), module Dial-in guidé par paquet, couche IA optionnelle chiffrée Fernet (Ollama LAN, OpenAI, Anthropic, Gemini, OpenRouter, OpenAI-compatible), Coach Barista avec repli sans IA, et scan intelligent de paquets avec consentement explicite.

## Phase 3 — Progression personnelle (`v0.3.0`) *(Terminée)*
- Statistiques avancées Recharts, profil gustatif radar transparent (`n`), Wrapped annuel sur données réelles, carnet de recettes (15 recettes de départ + préparation guidée), Barista Academy (3 niveaux + quiz + défauts gustatifs), carnet d'entretien matériel et moteur de découverte + liste d'envies.

## Phase 4 — Mobilité & Intégrations (`v0.4.0`) *(Terminée)*
- File hors connexion IndexedDB avec déduplication UUID, import/export CSV & JSON validé, alertes internes + ntfy + webhooks anti-SSRF, capteur REST Home Assistant avec jeton Bearer révocable, partage volontaire de recettes et documentation honnête des limites Web Bluetooth sur Safari iOS.

## Phase 5 — Version stable (`v1.0.0`) *(Terminée)*
- Uniformisation `v1.0.0`, licence MIT, workflows GitHub Actions CI & publication multi-arch GHCR (`linux/amd64`, `linux/arm64`, déclenchée uniquement par tag ou action manuelle), templates d'issues/PR, documentation complète (guides utilisateur, développeur, API, installation, intégrations, sauvegarde) et validation E2E complète Desktop + iPhone 15 Pro sur conteneur Docker réel.

---

## Pistes d'évolution post-`v1.0.0` (communauté)
- Support expérimental Web Bluetooth (Chromium desktop/Android) pour balances compatibles (Acaia, Felicita, Decent, Bookoo) en respectant la documentation des limites Safari iOS.
- Web Push VAPID natif optionnel (en complément de ntfy et webhooks).
- Import de profils de pression/débit externes (ex. machines profilées / réfractomètre TDS saisi manuellement).
- Traductions communautaires supplémentaires (ES, DE, IT).
