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

## Évolutions livrées post-`v1.0.0` *(Terminées)*
- **Refonte UX, biométrie & exploitation (`v1.1.0`)** : direction artistique éditoriale café de spécialité, tiroir **Tirage express** 1 tap, chronomètre 1re goutte 2 taps, Face ID / Touch ID / Passkeys (WebAuthn), recadrage caméra iPhone, suivi de l'eau (`water_type`), fenêtre de fraîcheur non dogmatique `J+N`, courbe d'évolution de dial-in, assistant de transition de moulin, sauvegardes quotidiennes SQLite WAL automatiques et modale éditoriale *Nouveautés*.
- **Durcissement sécurité, fiabilité & méthodes douces (`v1.1.1`)** : correctifs sauvegardes Docker (`EXDEV`), WebAuthn avec vérification biométrique obligatoire, protection SSRF/IDOR/CSV, isolement multi-utilisateurs côté client (cache TanStack Query & file hors connexion), découplage des verrous SQLite lors des appels IA, règles déterministes dédiées aux méthodes douces, élimination des requêtes N+1 et publication GHCR sur tags `v*.*.*` uniquement.
- **Coffee Budget, Coffee Passport & Coffee Academy v2 (`v1.2.0`)** : gestion complète des dépenses café synchronisée avec les paquets/matériel (coût direct vs coût complet amorti en `Decimal`, objectifs, prévisions, exports CSV), carte SVG hors-ligne de 25 pays producteurs avec tampons débloqués uniquement par de vraies dégustations et 11 succès, et Coffee Academy v2 (6 niveaux, 40 leçons bilingues, quiz multi-formats, 6 examens, répétition espacée SM-2, 6 ateliers reliés au journal et tuteur adapté au matériel).
- **Stabilité Web App / PWA & Prix par café (`v1.2.1`)** : prix au paquet, au kilo (`€/kg`) et coût par tasse affichés partout (Mes cafés, fiche café avec édition/suppression de paquet, Aujourd'hui, tableau *Prix & coût par café* dans Budget, recalcul automatique), durcissement PWA mobile (`ErrorBoundary`, `lazyWithRetry`, Service Worker `v3`, `no-cache`, suppression du filtre SVG lourd, anti-zoom iOS, tiroir Menu mobile 1 tap, gestion `401`), correctifs Recharts sombre / `step="0.01"` / exports Safari, et build Docker `frontend-builder` natif sur `$BUILDPLATFORM` (corrige le timeout QEMU ARM64).
- **Tirage express `0–10` & Conseils contextuels (`v1.2.2`)** : notation express de `0` à `10` par demi-points avec curseur et 5 ressentis facultatifs, moteur déterministe *Prochaine tasse* comparant les essais précédents et la recette de référence du même café/méthode selon le paquet, la torréfaction et le matériel (un seul ajustement chiffré + valeurs à conserver), méthodes distinctes espresso / filtre / immersion / cafetière italienne (moka ajoutée au journal et au dial-in), et détail du conseil enrichi sur *Aujourd'hui*.
- **Journal hors connexion, sécurité & performances (`v1.2.3`)** : correctif IA Academy Coach & Passport (`res.content`, quotas & `share_profile_context`), mode hors connexion PWA après redémarrage + horodatage figé + idempotence `client_id` (migration `c31b7a08e246_offline_and_budget`), exclusion durable des dépenses Budget supprimées et gestion multi-devises, durcissement sécurité (rate-limiter borné + par email, `BARISTAPP_ALLOW_LOCAL_NETWORK` admin par défaut, changement de mot de passe et gestion des sessions), allègement de `GET /dashboard/today` et des requêtes N+1, import JSON enrichi, nettoyage des photos WebP orphelines, sauvegardes compatibles macOS (`scripts/backup.sh`), typage API TypeScript, lazy-loading et améliorations a11y/i18n.

---

## Pistes d'évolution post-`v1.2.3` (communauté)
- Support expérimental Web Bluetooth (Chromium desktop/Android) pour balances compatibles (Acaia, Felicita, Decent, Bookoo) en respectant la documentation des limites Safari iOS.
- Web Push VAPID natif optionnel (en complément de ntfy et webhooks).
- Import de profils de pression/débit externes (ex. machines profilées / réfractomètre TDS saisi manuellement).
- Traductions communautaires supplémentaires (ES, DE, IT).
