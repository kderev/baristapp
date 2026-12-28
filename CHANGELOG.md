# Changelog

Toutes les modifications notables de **BaristApp** sont documentées dans ce fichier.
Le format suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le [versionnement sémantique](https://semver.org/lang/fr/).

## [1.3.0] — 2026-12-29 (Couleurs, repères et lisibilité)

- **Couvertures** — Chaque café sans photo reçoit une illustration stable, colorée d'après ses arômes. Elle apparaît sur l'accueil, dans Mes cafés, sur la fiche et dans le journal.
- **Navigation** — Barre latérale et barre mobile espresso, bouton Extraire mis en avant.
- **Aujourd'hui** — Tasses des 7 derniers jours. Date de fin du paquet estimée d'après les 14 derniers jours, à partir de trois extractions pesées réparties sur au moins trois jours.
- **Chronomètre** — Anneau de progression avec pour repère la durée de l'extraction de référence, de la mieux notée ou de la dernière, à méthode et convention de mesure égales. Signal unique au passage du repère.
- **Journal** — Recherche par café, arôme, commentaire ou moulin, sans tenir compte des accents. Regroupement par jour. Les extractions au-delà des 100 premières sont accessibles.
- **Record** — Un message signale une note supérieure à toutes les précédentes pour un café.
- **Corrigé** — L'API indique le fuseau des horodatages. Les heures s'affichaient en UTC. Une date envoyée avec un autre fuseau est convertie avant l'enregistrement.
- **Corrigé** — La recherche de cafés ignore les accents et traite « % » et « _ » comme du texte.
- Les suppressions utilisent la fenêtre de confirmation de l'application. Les nombres suivent la langue (18,5 g en français).
- Textes agrandis, contrastes renforcés, chiffres dans la même police que le texte. La palette crème et espresso et les titres Fraunces sont conservés.
- **Aujourd'hui** — Accueil allégé : le conseil du jour montre l'action et sa raison, le reste s'ouvre avec « Voir le détail ». Budget, Passeport et Academy tiennent dans une seule liste.
- **Mes cafés, fiche café et journal** — Moins de pastilles et de cadres imbriqués. Les actions secondaires d'une extraction sont regroupées dans le bouton « … ».
- **Academy, Passeport, Recettes et Découverte** — Leçons et pays en listes, ingrédients en lignes, filtres sur une seule ligne défilante sur mobile.
- **Paramètres** — Les raccourcis mobiles, déjà présents dans le menu, sont retirés. Les sessions actives affichent le navigateur et l'appareil.
- Navigation renommée : Budget, Passeport et Academy. Les pluriels sont accordés.

## [1.2.4] — 2026-12-24 (Notation simplifiée)

- La note sur 10 est accessible directement. Les réglages de recette et les détails de dégustation se déplient à la demande.
- Le ressenti express ne génère plus de note ni d’intensités fictives.

## [1.2.3] — 2026-12-16 (Journal hors connexion et sécurité)

- Le chronomètre et la saisie locale restent disponibles après un redémarrage hors connexion. Les envois répétés conservent une seule extraction.
- Le coach Academy et le Passeport respectent le quota IA et le choix de partage du profil.
- Les dépenses supprimées restent exclues. Les calculs du budget isolent les devises.
- Les réglages permettent de modifier le mot de passe, fermer des sessions et révoquer un jeton Home Assistant.
- Les connexions au réseau local sont réservées aux administrateurs par défaut. La variable `BARISTAPP_ALLOW_LOCAL_NETWORK=true` ouvre cet accès aux autres comptes.
- Requêtes allégées, import JSON enrichi, nettoyage des photos, sauvegardes compatibles macOS et navigation au clavier améliorée.

## [1.2.2] — 2026-12-15 (Tirage express et conseils de préparation)

- **Tirage express** — Note de 0 à 10 par demi-points, curseur et cinq ressentis facultatifs. Les scores sensoriels non renseignés restent vides.
- **Prochaine tasse** — Le moteur déterministe compare les essais précédents et la recette de référence du même café préparé avec la même méthode. Il tient compte du paquet, de la torréfaction et du matériel pour proposer un seul ajustement, avec des cibles chiffrées et les valeurs à conserver.
- **Méthodes** — Conseils distincts pour l’espresso, le filtre, l’immersion et la cafetière italienne. La méthode moka est disponible dans le journal et le dial-in.
- **Aujourd’hui** — Le détail du conseil précise le résultat recherché et la façon de le vérifier à la dégustation.

## [1.2.1] — 2026-12-14 (Stabilité Web App / PWA & Prix par café)

### Ajouté & Amélioré
- **Prix par café visibles partout** :
  - Bandeau de prix sur chaque carte dans **Mes cafés** (prix du paquet, équivalent `€/kg` et coût estimé par tasse), avec sélecteur de devise et aperçu en direct lors de l'ajout.
  - Synthèse financière sur la **fiche café** (prix du paquet, prix au kilo, coût réel moyen ou estimé à la tasse, total dépensé), cartes de paquets enrichies (prix/kg, valeur restante) avec **édition et suppression complètes d'un paquet**, et affichage du coût par extraction dans l'historique.
  - Nouvelle section **« Prix & coût par café »** dans **Coffee Budget** (`/api/v1/budget/dashboard` -> `coffee_prices`) listant tous les cafés chiffrés (même sans note) avec accès direct vers leur fiche.
  - Affichage du prix au kilo et coût estimé sur la carte du café actif dans **Aujourd'hui** et inclusion des extras/consommables dans le coût en direct sur **Nouvelle extraction**.
  - Recalcul automatique du coût des extractions liées et nettoyage de la dépense synchronisée lors de la modification ou suppression du prix d'un paquet.
- **Fiabilité Web App & PWA mobile** :
  - `ErrorBoundary` React + rechargement automatique anti-chunk obsolète (`lazyWithRetry`) après mise à jour serveur (plus d'écran blanc).
  - En-têtes `Cache-Control: no-cache` sur `index.html`, `sw.js` et `manifest.webmanifest`, cache Service Worker `baristapp-shell-v3` avec contrôle de `Content-Type` et vérification de mise à jour au retour au premier plan.
  - Suppression du filtre SVG `feTurbulence` plein écran (cause de saccades iOS/WebKit), police `16px` sur mobile pour supprimer le zoom involontaire iOS sur les champs, `touch-action: manipulation`, `color-scheme` natif clair/sombre et autorisation Google Fonts dans la CSP.
  - Nouvelle barre supérieure compacte et tiroir **Menu** sur mobile permettant d'accéder en 1 tap à tous les modules (Budget, Passport, Academy, Dial-In, Journal, Matériel…) depuis n'importe quel écran.
  - Gestion globale des sessions expirées (`401`) et bandeau de reconnexion lorsque le serveur est temporairement injoignable.

### Corrigé
- Correction de `step="0.1"` -> `step="0.01"` sur les champs de prix (les centimes comme `15,95 €` ne sont plus bloqués par le navigateur).
- Correction des infobulles Recharts en mode sombre (Coffee Budget, Statistiques, Évolution du dial-in), des bordures de grilles KPI 2 colonnes sur mobile, des libellés `/cup` restés en anglais en interface FR et de la grille 3 colonnes écrasée sur mobile dans la modale de dépense.
- Remplacement des boutons imbriqués dans des balises `<a>` / `<Link>` (exports CSV/JSON dans Coffee Budget et Intégrations, liens Paramètres et Coach) par des liens valides et fiables sur Safari/iOS.
- Affichage du prix d'achat sur les fiches Matériel et capture d'erreurs complète sur les actions asynchrones Matériel et Historique.

## [1.2.0] — 2026-12-01 (Coffee Budget, Coffee Passport & Coffee Academy)

### Ajouté
- **Coffee Budget (`/budget`, `/api/v1/budget/*`)** :
  - Gestion complète des dépenses café (grains, machines, moulins, accessoires, entretien, consommables, lait/ingrédients, autres) avec justificatif/photo Pillow EXIF-free et synchronisation automatique depuis les paquets (`coffee_bags`) et le catalogue matériel (`machines`, `grinders`, `accessories`) sans double saisie.
  - Calcul exact (`Decimal`) du **coût direct par tasse** (grains + lait/ingrédients + consommables) distinct du **coût complet avec amortissement matériel**, stocké sur chaque extraction (`direct_cost`, `full_cost`).
  - Tableau de bord financier avec filtres temporels (semaine, mois, trimestre, année, tout, période personnalisée), courbes d'évolution et répartition par catégorie (Recharts), meilleur rapport qualité-prix par café et par origine, comparaison coffee shop personnalisable, indicateur d'amortissement matériel avec hypothèses transparentes, objectifs mensuels/annuels avec alertes, historique, prévision de fin de mois et exports CSV sécurisés.
- **Coffee Passport (`/passport`, `/api/v1/passport/*`)** :
  - Carte interactive SVG sans service payant de 25 pays producteurs de la ceinture du café, avec zoom par région/continent, légende, compteurs et notes moyennes.
  - Fiches pays bilingues documentées (drapeau, culture, histoire, régions, variétés, altitudes, traitements, tendances aromatiques non dogmatiques, terroir, périodes de récolte, cafés dégustés et sources consultables).
  - Carnet de tampons façon passeport débloqués **uniquement par de vraies dégustations** (jamais par un simple achat ; origines explicitement renseignées pour les assemblages ; recalcul dynamique sur édition/suppression), 11 succès automatiques à critères transparents, statistiques personnelles distinguant pays producteur et pays de torréfaction (`roaster_country`), lien rapport qualité-prix avec Budget et recommandations d'origines (déterministes + IA optionnelle sans produits commerciaux inventés).
- **Coffee Academy v2 (`/academy`, `/api/v1/academy/*`)** :
  - Parcours structuré en 6 niveaux et 40 leçons complètes bilingues (Fondamentaux, Espresso, Boissons lactées, Méthodes douces, Science du café, Home Barista avancé) avec schémas techniques SVG, erreurs fréquentes, exercices pratiques, résumés et références.
  - Quiz multi-formats (QCM, Vrai/Faux, mises en situation, identification d'erreurs, calculs de ratios, analyse d'extractions), 6 examens de fin de niveau délivrant des attestations internes (distinctes de toute certification professionnelle), file de révision à répétition espacée (SM-2) et gamification saine (XP, 6 rangs, 8 badges, objectif hebdomadaire d'étude optionnel n'encourageant jamais une surconsommation de caféine).
  - 6 ateliers pratiques directement connectés au journal d'extraction (`academy_exercise_id`) sans second journal, et Tuteur pédagogique adapté au matériel enregistré (ex. De'Longhi La Specialista Arte, Kingrinder K2), 100 % fonctionnel hors IA et enrichi si un fournisseur IA est activé.
- **Interconnexions & Tableau de bord** : cartes synthétiques Budget, Passport et Academy sur `Aujourd'hui`, champs optionnels de coût/type de boisson dans le journal d'extraction, `roaster_country` sur les cafés et prix d'achat sur le matériel.
- **Migration Alembic** : `a9c4e2f81b3d_add_budget_passport_academy` (tables `budget_expenses`, `budget_settings`, `budget_history`, `academy_level_exams`, `academy_exercise_sessions`, `academy_user_settings` + colonnes additives non destructives).

## [1.1.1] — 2026-11-30 (Durcissement sécurité, fiabilité, performances & méthodes douces)

### Sécurité
- **Sauvegardes Docker & permissions** : staging temporaire dans `/app/data/backups` (corrige `EXDEV` entre partitions Docker), verrou de concurrence, archives en `0600` et validation stricte des chemins (`Path.is_relative_to`).
- **WebAuthn / Passkeys & Auth** : suppression de l'énumération d'e-mails et des listes d'identifiants inter-utilisateurs (discoverable credentials), vérification biométrique obligatoire (`require_user_verification=True`), origine/RP ID configurables (`BARISTAPP_WEBAUTHN_RP_ID`, `BARISTAPP_WEBAUTHN_ALLOWED_ORIGINS`), sérialisation atomique du bootstrap admin, garde anti-timing Argon2id et purge des rate-limiters.
- **SSRF, IA, Intégrations & Exports** : validation DNS + IPv4/IPv6 mappées sur les URLs sortantes, clé Gemini déplacée dans l'en-tête `x-goog-api-key`, `follow_redirects=False` et erreurs amont assainies, signature HMAC-SHA256 des webhooks, validation des clés étrangères par utilisateur (anti-IDOR), protection CSV contre l'injection de formules, révocation du jeton Home Assistant (`DELETE /api/v1/integrations/home-assistant/token`), en-têtes CSP/HSTS et limite `MAX_IMAGE_PIXELS` contre les bombes de décompression Pillow.
- **Isolement multi-utilisateurs côté client** : vidage complet du cache TanStack Query à la déconnexion/changement de compte, file hors connexion IndexedDB / `localStorage` cloisonnée par `user_id` avec synchronisation automatique et visibilité des échecs, et clé `baristapp_seen_release_${userId}` par utilisateur.

### Fiabilité & Expérience utilisateur
- **Concurrence SQLite & IA** : découplage du verrou d'écriture SQLite avant les appels HTTP vers les fournisseurs IA, vérification du consentement/quota avant l'enregistrement des images de scan, et incrémentation du quota IA uniquement après réponse valide.
- **Corrections métier & formulaires** : pré-remplissage et duplication cohérents entre café et paquet actif (avec conservation de `water_type`), validation stricte des imports JSON, suppression des références `photo_id` orphelines, correction de `burr_diameter_mm` et ordre sûr dans `GrinderTransitionModal`, correction de la note `0` dans les statistiques, et correction de la bande de torréfaction `light_medium`.
- **UI, Chronomètre & PWA** : portail `document.body` pour les modales et le chronomètre plein écran (échappe au `transform` des animations), `AudioContext` partagé sans fuite, écouteur `release` sur `WakeLock`, états d'erreur explicites sur les pages détail café / Dial-in, `?timer=1` branché sur le mode plein écran, et cache Service Worker mis à jour (`baristapp-shell-v2`).

### Performance, Café de spécialité & DevOps
- **Méthodes douces (`barista_rules.py`)** : règles déterministes adaptées aux extractions V60, Chemex, AeroPress, piston et cold brew (versement / lit de café et ratios d'eau proportionnels plutôt que WDT/galette espresso).
- **Élimination des requêtes N+1** : agrégations SQL par lots sur la liste des cafés, les conversations Coach et les sessions Dial-in.
- **Docker, CI/CD & scripts** : couche applicative en lecture seule (`chown` limité à `/app/data`), vérification préalable d'écriture dans `docker-entrypoint.sh`, parité complète `compose.yaml` / `compose.ghcr.yaml` / `.env.example`, qualité vérifiée avant publication GHCR, durcissement de `scripts/backup.sh` (`umask 077`, UTC, écriture atomique) et `scripts/dev.sh`, et documentation de conservation de `.secret_key` dans `docs/BACKUP_RESTORE.md`.

## [1.1.0] — 2026-11-29 (Refonte éditoriale, UX matin, Face ID, sauvegardes & Nouveautés)

### Ajouté & Amélioré
- **Direction artistique café de spécialité** : toile papier coton texturée, carte héro espresso avec jauge de stock, chronomètre façon instrument de précision, navigation groupée desktop, dock iPhone translucide et contraste adaptatif clair/sombre (`--accent-primary-fg`).
- **UX du matin & Biométrie** : tiroir **Tirage express** en 1 tap depuis Aujourd'hui (`QuickLogDrawer`), chronomètre à marquage 1re goutte en 2 taps (`ExtractionTimer`), icône œil pour afficher le mot de passe, auto-remplissage fiable du gestionnaire de mots de passe iOS, authentification **Face ID / Touch ID / Passkeys** (WebAuthn), et recadrage carré caméra iPhone (`ImageUpload`).
- **Outils café de spécialité** : suivi de l'eau utilisée (`water_type`), badge de fraîcheur non dogmatique `J+N` (`FreshnessBadge`), courbe d'évolution de dial-in par café (`CoffeeEvolutionChart`, chargement différé), et assistant de changement de moulin sans comparaison trompeuse de crans (`GrinderTransitionModal`).
- **Dégustation tactile** : diagnostic express 3 boutons, sélecteur de note 1–10 avec pas ±0,5 et roue aromatique optimisée pour le pouce.
- **Exploitation NAS / Dockge** : sauvegardes quotidiennes automatiques SQLite WAL avec rétention et téléchargement depuis Paramètres, publication automatique des images Docker ARM64/AMD64 sur GHCR à chaque push sur `main` (`compose.ghcr.yaml`).
- **Modale éditoriale « Nouveautés »** (`WhatsNewModal`, `frontend/src/data/releases.ts`) : affichée une seule fois par version après chaque mise à jour (synchronisée sur le profil utilisateur + `localStorage`, sans interrompre l'onboarding initial), et ré-ouvrable à tout moment depuis Paramètres ou le pied de barre latérale.

## [1.0.0] — 2026-11-28 (Phase 5 — Première version stable)

### Ajouté & Finalisé
- **Version stable `v1.0.0`** : uniformisation des versions backend, frontend, interface et `compose.yaml`, ajout de la licence MIT (`LICENSE`).
- **CI/CD & Modèles GitHub** : workflow CI (`.github/workflows/ci.yml` : Ruff, Pytest, TypeScript, Vitest, Vite build et test fumée Docker), workflow multi-arch GHCR ARM64/AMD64 (`.github/workflows/docker-publish.yml`, déclenché uniquement sur tag `v*.*.*` ou action manuelle), templates d'issues et de Pull Request.
- **Documentation finale complète** : `README.md`, `ROADMAP.md`, `docs/API.md`, `docs/INSTALLATION.md`, `docs/USER_GUIDE.md`, `docs/DEVELOPER_GUIDE.md` et `docs/INTEGRATIONS.md`.
- **Validation E2E complète `v1.0.0`** : parcours intégral des modules Phases 1 à 4 sur conteneur Docker réel (`Desktop 1440×900` et `iPhone 15 Pro 393×852`), vérification persistance au redémarrage et sauvegarde à chaud `./scripts/backup.sh`.

## [0.4.0] — 2026-11-28 (Phase 4 — Mobilité, Hors-ligne & Intégrations)

### Ajouté
- **Mode hors connexion & file IndexedDB** (`offlineDb.ts`, `OfflineSyncProvider.tsx`) : enregistrement d'extractions hors connexion avec déduplication par `clientId` UUID, bandeau d'état non synchronisé explicite et synchronisation automatique au retour du réseau (aucun secret jamais mis en cache).
- **Importation & Exportation des données** (`/api/v1/data/export/*`, `/api/v1/data/import/full`) : exports CSV (extractions, cafés), JSON (recettes, export complet sans secrets) et import JSON validé non destructif avec déduplication et confirmation explicite.
- **Notifications, ntfy, Webhooks & Home Assistant** (`/integrations`, `notification_preferences`, `shared_recipe_links`) : alertes locales par catégorie (stock faible, entretien dû, dial-in actif), tests ntfy/webhooks anti-SSRF, jeton Bearer révocable en lecture seule pour capteur REST Home Assistant, partage volontaire de recettes et étude honnête des balances Bluetooth / limites Safari iOS (`docs/INTEGRATIONS.md`).
- **Code splitting** : chargement différé (`React.lazy`) de `StatsPage` (Recharts) pour accélérer le démarrage PWA sur iPhone.

## [0.3.0] — 2026-11-28 (Phase 3 — Progression personnelle)

### Ajouté
- **Statistiques avancées, Profil gustatif & Wrapped annuel** (`/stats`, `backend/app/services/stats.py`, Recharts) : filtres par période/méthode/café/torréfacteur/matériel, consommation et dépenses réelles, écart-type de régularité, radar gustatif transparent avec taille d'échantillon `n`, et rétrospective annuelle Wrapped 100 % fondée sur les données réelles.
- **Carnet de recettes** (`/recipes`, `recipes` table + 15 recettes de départ bilingues FR/EN) : création/édition/suppression personnelle, conversion d'une extraction réussie en recette, export JSON et mode **Préparation guidée** étape par étape avec chronomètre intégré.
- **Barista Academy** (`/academy`, `academy_progress`) : parcours Débutant, Intermédiaire et Avancé scientifiquement nuancés, quiz interactifs notés, exercices pratiques, sources vérifiables et suggestion automatique de leçons reliées aux défauts gustatifs récurrents observés.
- **Carnet d'entretien du matériel** (`/maintenance`, `maintenance_schedules`, `maintenance_logs`) : rappels configurables par jours et/ou nombre d'extractions, historique des opérations et aucune procédure fabricant inventée.
- **Découverte de cafés** (`/discovery`) : recommandations génériques d'origines/procédés/variétés expliquées selon le profil gustatif + mode *Sortir de mes habitudes* + ajout en liste d'envies (sans jamais inventer de produit commercial ou prix).

## [0.2.0] — 2026-11-28 (Phase 2 — Intelligence & Dial-in)

### Ajouté
- **Étape 2A** : Moteur de recommandations barista déterministe 100 % sans IA (`backend/app/services/barista_rules.py`, `GET /api/v1/extractions/{id}/recommendation`, Dashboard Aujourd'hui) et module **Dial-in intelligent** (`dial_in_sessions`, `dial_in_steps`, migration Alembic `847cf4c3076a`, pages `DialInPage` & `DialInSessionPage` + `RecommendationCard`).
- **Étape 2B** : Couche fournisseurs IA optionnelle (`OpenAI`, `Anthropic`, `Google Gemini`, `OpenRouter`, `Ollama` LAN, API compatible OpenAI) avec chiffrement Fernet des clés API au repos (`crypto.py`), protection SSRF, test de connexion, limites mensuelles et désactivation complète ; **Coach Barista** conversationnel (`/coach`) ancré sur les données réelles avec mode de secours déterministe sans clé API ; **Scan intelligent de paquets** (`POST /api/v1/ai/scan-bag`) avec consentement explicite et signalement des champs incertains.
- Tests Pytest (`test_barista_rules_and_dial_in.py`, `test_ai_coach_and_scan.py`) et Vitest (`recommendationCard.test.tsx`).

## [0.1.0] — 2026-11-28 (Phase 1 — MVP fonctionnel)

### Ajouté
- Étape 0 : Architecture technique (`ARCHITECTURE.md`), modèle de menace et sécurité (`SECURITY.md`), feuille de route (`ROADMAP.md`), conventions (`AGENTS.md`), guide de contribution (`CONTRIBUTING.md`), identité visuelle vectorielle (`docs/brand/logo.svg`), configuration de base (`.gitignore`, `.dockerignore`, `.env.example`).
- Phase 1A (Backend MVP `v0.1.0`) : API FastAPI complète (`/api/v1`), SQLite WAL + migrations Alembic, authentification Argon2id + cookies `HttpOnly` + CSRF + rate limiting, onboarding & profil, matériel (machines, moulins, accessoires + historique des réglages), cafés & paquets/lots séparés, journal d'extraction avec snapshots historiques, calculs sans division par zéro, déduction/réconciliation automatique du stock, évaluation gustative & arômes, uploads d'images sanitizés Pillow (suppression EXIF), dashboard Aujourd'hui et suite de tests Pytest (16 tests).
- Phase 1B (Frontend & PWA MVP `v0.1.0`) : interface React 19 + TypeScript + Vite 6 + Tailwind CSS v4 bilingue FR/EN, thèmes clair/sombre/système, direction artistique café de spécialité, navigation mobile 5 onglets (safe-area iPhone) + sidebar desktop, écrans Auth/Bootstrap, Onboarding progressif, Aujourd'hui, Mes cafés & paquets/lots, Mon matériel, Nouvelle extraction (modes Rapide/Avancé/Reproduction), Chronomètre plein écran horodaté hors-ligne (WakeLock, haptique, son), Évaluation gustative & Roue aromatique SVG originale (12 familles), Journal & comparaison côte à côte, Paramètres, PWA installable (`manifest.webmanifest`, icônes PNG/SVG, `sw.js`, `offline.html`) et tests Vitest (5 tests).
- Phase 1C (Docker, Validation E2E & Documentation `v0.1.0`) : `Dockerfile` multi-stage non-root (compatible ARM64/AMD64, 335 Mo, ~63 MiB RAM au repos), `compose.yaml` (port 8096, `cap_drop: ALL`, `no-new-privileges`, UID/GID configurable), `scripts/dev.sh`, `scripts/backup.sh` (sauvegarde SQLite WAL à chaud), tests E2E & inspection visuelle Playwright Desktop (`1440×900`) + iPhone 15 Pro (`393×852`), test de persistance après redémarrage Docker, et documentation complète (`README.md`, `docs/INSTALLATION.md`, `docs/BACKUP_RESTORE.md`, `docs/API.md`, `docs/TROUBLESHOOTING.md`).
