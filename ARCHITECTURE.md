# Architecture — BaristApp

Ce document définit l'architecture technique, le modèle de données, les parcours utilisateurs, la direction artistique et les décisions structurantes de **BaristApp** (`baristapp`).

---

## 1. Principes directeurs

1. **Auto-hébergement simple (Single Container)** : un seul conteneur Docker embarquant l'API Python/FastAPI, les fichiers statiques du frontend React compilés, la base SQLite en mode WAL et le stockage local des images. Aucune base externe (PostgreSQL, Redis) n'est requise.
2. **Faible empreinte matérielle** : conçu pour tourner confortablement sur un Raspberry Pi 4/5 (ARM64) comme sur AMD64, aux côtés d'autres services Docker, sans serveur Node.js en production.
3. **100 % fonctionnel sans IA** : toutes les fonctions cœur (journal, chronomètre, évaluation, matériel, bibliothèque de cafés, statistiques, recommandations déterministes) fonctionnent en autonomie complète et hors-ligne pour les actions terrain.
4. **Intégrité de l'historique café** :
   - Distinction stricte entre un **café** (fiche produit/origine) et ses **paquets / lots** (torréfaction, poids, stock, prix).
   - La modification ou suppression d'un matériel ou d'un café ne détruit ni n'altère rétroactivement les extractions passées (snapshots + `ON DELETE SET NULL`).
   - Aucune équivalence implicite entre les réglages de deux moulins différents.
5. **Multi-utilisateurs natif** : modèle de données cloisonné par `user_id` dès la v0.1.0, avec un démarrage simple pour usage personnel (création sécurisée du premier compte administrateur).

---

## 2. Vue d'ensemble du système

```mermaid
flowchart TB
    subgraph Client["Client (iPhone Safari PWA / Desktop / Android)"]
        UI["React + TypeScript + Tailwind CSS"]
        SW["Service Worker + Cache Statique"]
        Timer["Chronomètre horodaté (offline-ready)"]
        IDB["IndexedDB (Phase 4 : file de synchro)"]
    end

    subgraph Container["Conteneur Docker unique : baristapp (non-root, port 8080)"]
        FastAPI["FastAPI + Uvicorn (Python 3.12)"]
        Static["SPA statique compilée (Vite dist/)"]
        Auth["Auth & Sessions (Argon2id + cookies HttpOnly)"]
        Domain["Services métier (Calculs, Stocks, Règles barista, IA)"]
        Alembic["Migrations Alembic contrôlées"]
        SQLite[("SQLite WAL\n/app/data/baristapp.db")]
        Uploads["Images sanitizées\n/app/data/uploads/"]
    end

    subgraph Optional["Intégrations optionnelles (Phases 2–4)"]
        LLM["Fournisseur IA\n(Ollama LAN / OpenAI / Anthropic / Gemini / OpenRouter)"]
        HA["Home Assistant / ntfy / Webhooks"]
    end

    Client <-->|"HTTPS / JSON (/api/v1)"| FastAPI
    FastAPI --> Static
    FastAPI --> Auth --> Domain
    Domain --> SQLite
    Domain --> Uploads
    Alembic --> SQLite
    Domain -.->|"Si activé et configuré"| LLM
    Domain -.->|"Optionnel"| HA
```

### Décisions techniques structurantes

| Domaine | Choix | Justification |
| :--- | :--- | :--- |
| **Frontend** | React 19 + TypeScript + Vite + Tailwind CSS v4 + Radix UI (style shadcn/ui) + Lucide Icons + TanStack Query + Recharts + i18next | Écosystème moderne, accessible, léger en bundle, support natif des tokens CSS pour thèmes clair/sombre/auto et i18n FR/EN. |
| **Backend** | Python 3.12 + FastAPI + SQLAlchemy 2.0 + Pydantic v2 + Alembic | Typage fort bout en bout, documentation OpenAPI automatique, écosystème riche pour calculs, traitement d'images (Pillow) et connecteurs IA. |
| **Base de données** | SQLite 3 en mode `WAL` (`PRAGMA foreign_keys=ON`, `busy_timeout=5000`, `synchronous=NORMAL`) | Zéro administration, sauvegardable par copie/backup SQLite en ligne, performances excellentes sur Raspberry Pi. |
| **Production** | Multi-stage Dockerfile (`node:22-alpine` pour le build frontend → `python:3.12-slim` pour le runtime) | Pas de Node.js en production, image légère multi-arch `linux/arm64` & `linux/amd64`. |
| **Sessions & Auth** | Cookies signés `HttpOnly` + table `user_sessions` (révocation immédiate) + header CSRF `X-CSRF-Token` | Plus sûr que `localStorage` contre XSS, compatible PWA Safari iOS, révocation multi-appareils. |
| **Identifiants** | UUIDv4 (stockés en `TEXT` 36 caractères) | Facilite la future synchronisation hors-ligne (Phase 4) sans collision d'ID auto-incrémentés. |

---

## 3. Arborescence du dépôt

```text
baristapp/
├── backend/
│   ├── app/
│   │   ├── main.py                  # Point d'entrée FastAPI, middlewares, static SPA
│   │   ├── core/
│   │   │   ├── config.py            # Configuration typée (env vars, chemins /app/data)
│   │   │   ├── database.py          # Engine SQLite WAL, SessionLocal, pragmas
│   │   │   ├── security.py          # Argon2id, tokens de session, CSRF, rate-limit
│   │   │   └── uploads.py           # Validation MIME/taille, re-encodage Pillow, strip EXIF
│   │   ├── models/                  # Modèles SQLAlchemy 2.0
│   │   ├── schemas/                 # Schémas Pydantic v2 (entrée/sortie)
│   │   ├── api/
│   │   │   └── v1/                  # Routeurs REST (/auth, /profile, /equipment, /coffees, /extractions, /dashboard, /health)
│   │   └── services/                # Logique métier (calculs extraction, stocks, règles barista, IA)
│   ├── alembic/                     # Migrations versionnées
│   ├── alembic.ini
│   ├── pyproject.toml               # Dépendances Python + config pytest/ruff
│   └── tests/                       # Tests unitaires, intégration, sécurité, persistance
├── frontend/
│   ├── public/
│   │   ├── icons/                   # Icônes PWA (SVG, 192, 512, maskable, apple-touch-icon)
│   │   ├── manifest.webmanifest     # Web App Manifest
│   │   └── sw.js                    # Service Worker (cache app shell + fallback offline)
│   ├── src/
│   │   ├── app/                     # Providers (QueryClient, Theme, I18n, Auth), Router
│   │   ├── components/
│   │   │   ├── ui/                  # Primitives accessibles (Button, Input, Card, Dialog, Sheet, Tabs, Slider, Badge, Toast, Skeleton)
│   │   │   ├── layout/              # AppShell (Sidebar desktop + BottomNav mobile 5 entrées + SafeArea)
│   │   │   ├── timer/               # ExtractionTimer (plein écran, WakeLock, haptique, horodatages)
│   │   │   └── tasting/             # AromaWheel SVG originale + sliders sensoriels
│   │   ├── features/                # Modules métier (auth, onboarding, today, coffees, equipment, extractions, settings)
│   │   ├── i18n/                    # Traductions fr.json et en.json
│   │   ├── lib/                     # Client API typé, calculs locaux, formatage, stockage
│   │   └── styles/                  # Design tokens CSS (thèmes clair/sombre, typographie)
│   ├── package.json
│   ├── vite.config.ts
│   └── tests/                       # Tests unitaires Vitest
├── e2e/                             # Tests Playwright (Desktop + Mobile iPhone 15 Pro)
├── docs/                            # Guides détaillés (installation, API, utilisateur, sauvegarde, dépannage)
├── scripts/                         # Scripts dev, backup, vérification
├── .github/                         # Workflows CI/CD et templates (prêts pour publication future)
├── Dockerfile
├── compose.yaml
├── .env.example
├── ARCHITECTURE.md
├── SECURITY.md
├── ROADMAP.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── AGENTS.md
└── README.md
```

---

## 4. Modèle de données

Le schéma est pensé dès la Phase 1 pour supporter proprement les évolutions des Phases 2 à 5 sans rupture.

```mermaid
erDiagram
    users ||--|| user_profiles : has
    users ||--o{ user_sessions : has
    users ||--o{ machines : owns
    users ||--o{ grinders : owns
    users ||--o{ accessories : owns
    users ||--o{ coffees : catalogs
    users ||--o{ extractions : logs

    coffees ||--o{ coffee_bags : has_lots
    coffees ||--o{ extractions : brewed_in
    coffee_bags ||--o{ extractions : consumed_by
    machines ||--o{ extractions : used_in
    grinders ||--o{ extractions : used_in

    extractions ||--o| tasting_evaluations : evaluated_by
    tasting_evaluations ||--o{ tasting_aromas : has_notes
    extractions ||--o{ extraction_accessories : uses
    accessories ||--o{ extraction_accessories : linked_to
```

### Tables Phase 1 (MVP v0.1.0)

1. **`users`**
   - `id` (UUID PK), `email` (UNIQUE, normalisé en minuscules), `password_hash` (Argon2id), `role` (`admin` | `user`), `is_active` (bool), `created_at`, `updated_at`.
2. **`user_sessions`**
   - `id` (UUID PK), `user_id` (FK `users.id` CASCADE), `token_hash` (SHA-256 du cookie aléatoire), `csrf_token`, `user_agent`, `expires_at`, `created_at`, `last_seen_at`.
3. **`user_profiles`**
   - `user_id` (PK/FK `users.id` CASCADE), `display_name`, `experience_level` (`beginner` | `amateur` | `enthusiast` | `experienced`), `goals` (JSON array), `preferred_methods` (JSON array), `preferred_drinks` (JSON array), `aroma_preferences` (JSON array), `preferred_roast_levels` (JSON array), `locale` (`fr` | `en`), `theme` (`light` | `dark` | `system`), `default_timer_convention` (`pump_start` | `first_drop` | `preinfusion_end` | `custom`), `onboarding_completed` (bool), `updated_at`.
4. **`machines`**
   - `id` (UUID PK), `user_id` (FK CASCADE), `brand`, `model`, `machine_type` (`espresso_semi_auto` | `espresso_manual` | `espresso_auto` | `filter` | `other`), `portafilter_diameter_mm` (int nullable), `compatible_baskets` (JSON array), `available_settings` (JSON object), `temperature_options` (JSON array), `has_preinfusion` (bool nullable), `purchase_date` (date nullable), `photo_path` (nullable), `official_docs_url` (nullable), `technical_notes` (text nullable), `is_default` (bool), `is_archived` (bool), `created_at`, `updated_at`.
5. **`grinders`**
   - `id` (UUID PK), `user_id` (FK CASCADE), `brand`, `model`, `grinder_type` (`manual` | `electric_single_dose` | `electric_hopper` | `integrated`), `burr_type` (`conical` | `flat` | `other` nullable), `burr_diameter_mm` (float nullable), `adjustment_type` (`stepped` | `stepless` nullable), `adjustment_unit` (string, ex. `"clics"`, `"graduations"`, `"microns"`), `zero_point_reference` (string nullable), `purchase_date` (date nullable), `notes` (text nullable), `is_default` (bool), `is_archived` (bool), `created_at`, `updated_at`.
6. **`accessories`**
   - `id` (UUID PK), `user_id` (FK CASCADE), `name`, `category` (`scale` | `tamper` | `wdt` | `distributor` | `puck_screen` | `portafilter` | `basket` | `milk_pitcher` | `water_filter` | `other`), `brand` (nullable), `model` (nullable), `specs` (text nullable), `is_archived` (bool), `created_at`, `updated_at`.
7. **`coffees`** (caractéristiques intrinsèques d'un café)
   - `id` (UUID PK), `user_id` (FK CASCADE), `name`, `roaster` (nullable), `origin_country` (nullable), `region` (nullable), `farm_or_producer` (nullable), `varietal` (nullable), `altitude` (nullable), `process` (nullable), `roast_level` (`light` | `light_medium` | `medium` | `medium_dark` | `dark` nullable), `advertised_notes` (JSON array), `perceived_notes` (JSON array), `status` (`in_stock` | `active` | `finished` | `wishlist`), `is_favorite` (bool), `personal_rating` (float nullable, 0–10), `comments` (text nullable), `roaster_url` (nullable), `photo_path` (nullable), `created_at`, `updated_at`.
8. **`coffee_bags`** (paquet / lot spécifique permettant le rachat sans perte d'historique)
   - `id` (UUID PK), `user_id` (FK CASCADE), `coffee_id` (FK `coffees.id` CASCADE), `roast_date` (date nullable), `purchase_date` (date nullable), `opened_date` (date nullable), `finished_date` (date nullable), `initial_weight_g` (float nullable), `remaining_weight_g` (float nullable), `price` (float nullable), `currency` (string default `"EUR"`), `status` (`unopened` | `active` | `finished`), `lot_notes` (text nullable), `created_at`, `updated_at`.
9. **`extractions`**
   - `id` (UUID PK), `user_id` (FK CASCADE), `extracted_at` (datetime UTC), `coffee_id` (FK `coffees.id` SET NULL), `coffee_bag_id` (FK `coffee_bags.id` SET NULL), `machine_id` (FK `machines.id` SET NULL), `grinder_id` (FK `grinders.id` SET NULL).
   - **Snapshots immuables** : `coffee_name_snapshot`, `machine_name_snapshot`, `grinder_name_snapshot`, `grinder_unit_snapshot` (garantit l'intégrité historique si un équipement ou café est renommé ou supprimé).
   - **Paramètres** : `method` (`espresso` | `ristretto` | `lungo` | `v60` | `aeropress` | `chemex` | `french_press` | `cold_brew` | `other`), `grind_setting` (string nullable), `dose_g` (float nullable), `yield_g` (float nullable), `duration_s` (float nullable), `timer_convention` (`pump_start` | `first_drop` | `preinfusion_end` | `custom`), `preinfusion_s` (float nullable), `temperature_label` (string nullable, supporte `"93°C"` ou `"Niveau 2"`), `pressure_bar` (float nullable — uniquement si réellement mesurée), `basket_type` (string nullable), `puck_prep_quality` (`poor` | `average` | `good` | `excellent` nullable), `notes` (text nullable), `photo_path` (nullable), `is_favorite` (bool), `is_reference` (bool).
   - **Champs calculés stockés** (recalculés côté serveur) : `brew_ratio` (`yield_g / dose_g` uniquement si `dose_g > 0` et `yield_g > 0`), `avg_flow_rate_g_s` (`yield_g / duration_s` uniquement si `duration_s > 0` et `yield_g > 0`), `estimated_cost` (calculé depuis le paquet si `price > 0`, `initial_weight_g > 0` et `dose_g > 0`).
   - `created_at`, `updated_at`.
10. **`extraction_accessories`** (association N-N entre `extractions` et `accessories`).
11. **`tasting_evaluations`** (relation 1-1 avec `extractions`)
    - `id` (UUID PK), `extraction_id` (UNIQUE FK `extractions.id` CASCADE), `overall_rating` (float 0–10 nullable), `acidity` (int 1–5 nullable), `acidity_quality` (`pleasant_fruity` | `balanced` | `unpleasant_sharp` nullable), `bitterness` (int 1–5 nullable), `bitterness_quality` (`pleasant_cocoa` | `balanced` | `excessive_harsh` nullable), `sweetness` (int 1–5 nullable), `body` (int 1–5 nullable), `mouthfeel` (`watery` | `silky` | `creamy` | `syrupy` | `astringent_dry` nullable), `astringency` (int 1–5 nullable), `balance` (int 1–5 nullable), `finish_length` (int 1–5 nullable), `intensity` (int 1–5 nullable), `tasting_notes` (text nullable).
12. **`tasting_aromas`** (arômes sélectionnés sur la roue aromatique)
    - `id` (UUID PK), `evaluation_id` (FK `tasting_evaluations.id` CASCADE), `category` (enum 12 familles), `descriptor` (string), `intensity` (int 1–3).

### Tables prévues Phases 2–4 (extension sans rupture)
- Phase 2 : `dial_in_sessions`, `dial_in_steps`, `ai_provider_configs`, `coach_conversations`, `coach_messages`.
- Phase 3 : `recipes`, `recipe_steps`, `maintenance_logs`, `maintenance_schedules`, `academy_progress`, `coffee_wishlist`.
- Phase 4 : `notification_preferences`, `webhook_endpoints`, `sync_queue_metadata`.

---

## 5. Direction artistique & Design System

### Identité visuelle
- **Esprit** : éditorial, artisanal, précis et chaleureux — inspiré des cartes de torréfacteurs de spécialité et de la rigueur d'ergonomie des applications mobiles Apple.
- **Logo** : icône géométrique originale représentant un porte-filtre / tasse vu en coupe minimaliste avec une goutte d'extraction dorée, déclinée en SVG vectoriel et icônes PWA (`192x192`, `512x512`, `apple-touch-icon`).

### Palette de couleurs (tokens sémantiques)

| Token | Mode Clair | Mode Sombre | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-canvas` | `#F7F3EC` (Crème chaud) | `#141210` (Noir charbon profond) | Fond principal |
| `--bg-surface` | `#FFFDF9` (Blanc cassé) | `#1D1A17` (Charbon élevé) | Cartes et panneaux |
| `--bg-subtle` | `#EFE8DC` (Beige doux) | `#28231E` (Espresso sombre) | Surfaces secondaires, champs |
| `--border-subtle` | `#E2D7C5` (Sable clair) | `#342D26` (Brun fumé) | Bordures fines 1px |
| `--text-primary` | `#231812` (Brun espresso) | `#F4EFE6` (Crème doux) | Titres et corps |
| `--text-secondary` | `#69594D` (Cacao mat) | `#B5A798` (Sable chaud) | Métadonnées, labels |
| `--accent-primary` | `#5C6B4D` (Vert olive) | `#8CA177` (Olive lumineux) | Actions principales, états positifs |
| `--accent-warm` | `#A66A3E` (Caramel ambré) | `#D08D58` (Cuivre torréfié) | Accent café, chronomètre actif |
| `--danger` | `#B5453A` (Terre cuite) | `#E06C60` | Suppression, erreurs |

### Typographie
- **Titres & éditorial** : `Fraunces` (serif contemporaine chaleureuse, fallback Georgia) — utilisé avec modération sur les titres de pages et salutation.
- **Interface & corps** : `Plus Jakarta Sans` (sans-serif géométrique très lisible, fallback système `-apple-system, BlinkMacSystemFont`).
- **Données chiffrées & chronomètre** : `JetBrains Mono` avec `font-variant-numeric: tabular-nums` pour les poids (18.0 g), ratios (1:2.0), temps (27.4 s) et réglages de mouture sans tremblement visuel.

### Règles d'ergonomie mobile-first
- Respect strict des zones sécurisées iOS (`env(safe-area-inset-top)`, `env(safe-area-inset-bottom)`), `viewport-fit=cover`.
- Zones tactiles minimales de `44×44 px` sur les boutons et contrôles principaux.
- Navigation mobile inférieure à **5 entrées** :
  1. **Aujourd'hui** (Dashboard)
  2. **Mes cafés** (Bibliothèque & lots)
  3. **Extraire** (Bouton central mis en valeur → Journal rapide + Chronomètre)
  4. **Matériel** en Phase 1 (ou **Coach** dès Phase 2, avec accès direct au Coach/Matériel/Statistiques depuis le menu) — *Décision transparente* : en Phase 1, les 5 entrées mobiles sont **Aujourd'hui**, **Mes cafés**, **Nouvelle extraction**, **Matériel**, **Profil/Paramètres** (avec un accès clair aux modules « Bientôt en Phase 2/3 » uniquement dans le menu secondaire, sans bouton mort). Dès la Phase 2, l'entrée **Coach** reprend la 4e position et **Matériel** est accessible depuis Profil & Navigation latérale desktop.
- Sur desktop (`≥ 1024px`) : barre latérale fixe élégante regroupant les rubriques actives de la phase courante, avec mention explicite et honnête du statut des phases futures dans la feuille de route.

---

## 6. Parcours utilisateurs clés (Phase 1)

1. **Première installation (Bootstrap & Onboarding)** :
   - Aucun compte existant → écran de création du premier compte administrateur (email + mot de passe fort).
   - Assistant d'onboarding progressif en 4 étapes courtes (toutes les étapes secondaires sont passables) : Profil & niveau → Matériel (machine, moulin, diamètre porte-filtre, accessoires) → Préférences gustatives & torréfaction → Résumé prêt à l'emploi.
   - Crée automatiquement le profil et les fiches matériel si renseignées.
2. **Enregistrement d'un espresso en < 15 secondes (Mode Rapide)** :
   - Pré-remplissage automatique à partir de la dernière extraction du même café et du même matériel.
   - Chronomètre intégré (démarrage en un tap, mode plein écran optionnel, calcul par horodatages résistant au passage en arrière-plan).
   - Calcul temps réel du ratio (`1:2.0`), du débit moyen (`1.3 g/s`) et du coût estimé.
   - Déduction automatique du poids de la dose sur le paquet actif (si renseigné).
   - Évaluation gustative rapide (note /10 + curseurs essentiels + roue aromatique interactive).
3. **Consultation quotidienne (Dashboard Aujourd'hui)** :
   - Affiche uniquement des faits réels : salutation personnalisée, café actif + photo + stock estimé + jours depuis torréfaction, dernière extraction et meilleure extraction de ce café, recette de référence si marquée, accès direct au chronomètre et à la nouvelle extraction.
   - Si aucune extraction n'existe encore : état vide guidant concrètement vers l'ajout d'un premier café ou d'une première extraction (jamais de conseil inventé).

---

## 7. Stratégie de tests et critères de validation

- **Backend (Pytest)** : tests unitaires (calculs ratio/débit/coût/stock, division par zéro, extraction partielle), tests API complets (auth, sessions, CSRF, permissions inter-utilisateurs, CRUD matériel/cafés/lots/extractions/évaluations, suppression café/matériel préservant l'historique, validation d'images), tests de persistance après réouverture de connexion SQLite et migrations Alembic.
- **Frontend (Vitest)** : tests des calculs locaux, du chronomètre basé sur horodatages (reprise après arrière-plan), des composants clés.
- **End-to-End & Visuel (Playwright)** : parcours complet création compte → onboarding → ajout matériel → ajout café → extraction avec chronomètre → évaluation → dashboard, vérifié sur viewport Desktop (`1440×900`) et Mobile iPhone 15 Pro (`393×852`) avec inspection des captures d'écran.
- **Docker** : build de l'image, démarrage via `docker compose up -d --build`, vérification `/api/v1/health`, redémarrage du conteneur et vérification de la persistance du volume `/app/data`.

---

## 8. Extension v1.2.0 — Coffee Budget, Coffee Passport & Coffee Academy v2

La migration Alembic `a9c4e2f81b3d_add_budget_passport_academy` (entièrement additive et réversible) introduit les tables et colonnes interconnectées suivantes :

- **Coffee Budget (`backend/app/models/budget.py`, `services/budget.py`, `api/v1/budget.py`)** :
  - `budget_expenses` : registre des dépenses par catégorie (`coffee_beans`, `machine`, `grinder`, `accessory`, `maintenance`, `consumables`, `milk_ingredients`, `other`), justificatif photo (`photo_id`), clés étrangères optionnelles `SET NULL` vers `coffee_bags`, `machines`, `grinders` et `accessories` pour éviter toute double saisie.
  - `budget_settings` & `budget_history` : budgets mensuel/annuel, prix coffee shop de référence (y compris boissons personnalisées), objectifs d'économies, option d'amortissement matériel et historique mensuel.
  - Colonnes sur `machines`/`grinders`/`accessories` (`purchase_price`, `purchase_currency`, `amortization_shots`) et sur `extractions` (`drink_type`, `extra_ingredients_cost`, `consumables_cost`, `direct_cost`, `full_cost`) avec calculs exacts `Decimal`.
- **Coffee Passport (`services/passport_atlas.py`, `services/passport.py`, `api/v1/passport.py`)** :
  - Atlas documenté de 25 pays producteurs (coordonnées carte SVG sans service externe payant, histoire, terroir, régions, variétés, altitudes, traitements, tendances aromatiques non dogmatiques, sources).
  - Tampons calculés dynamiquement à partir des **extractions réelles** (un simple achat dans `coffee_bags` ne débloque aucun tampon ; les assemblages ne comptabilisent que les origines explicitement renseignées).
  - Distinction pays producteur (`coffees.origin_country`) vs pays de torréfaction (`coffees.roaster_country`), croisement rapport qualité-prix avec Coffee Budget et recommandations déterministes + IA optionnelle.
- **Coffee Academy v2 (`models/progression.py`, `services/academy_curriculum_l1_l3.py`, `academy_curriculum_l4_l6.py`, `academy_service.py`, `api/v1/academy.py`)** :
  - 6 niveaux / 40 leçons complètes bilingues, 4 schémas SVG techniques, quiz multi-formats, 6 examens de fin de niveau (`academy_level_exams`) avec attestations internes, répétition espacée SM-2 sur `academy_progress`, gamification saine (`academy_user_settings`), 6 ateliers pratiques reliés directement à `extractions.academy_exercise_id` via `academy_exercise_sessions`, et tuteur pédagogique adapté au matériel réel de l'utilisateur.

