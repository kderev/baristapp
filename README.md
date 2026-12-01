# BaristApp

*« Votre café, sublimé. »* — *« Brew better. Taste more. »*

**BaristApp** (`baristapp`) est une application personnelle, auto-hébergée et mobile-first dédiée au café de spécialité. Elle accompagne les amateurs — du débutant au barista expérimenté — pour enregistrer leurs extractions, affiner leurs réglages (dial-in), comprendre leurs préférences gustatives, entretenir leur matériel et progresser au quotidien.

> **Version actuelle : `v1.2.0` (Version stable)**
> 100 % fonctionnelle sans clé API ni abonnement. Un seul conteneur Docker léger, compatible **ARM64** (Raspberry Pi 4/5, Apple Silicon) et **AMD64**, sans PostgreSQL ni Redis requis.

---

## Fonctionnalités complètes (`v1.2.0`)

### Cœur quotidien & Extraction
- **Dashboard « Aujourd'hui »** : salutation personnalisée, café actif, photo du paquet, fraîcheur (`J+N`), stock estimé, dernière/meilleure/référence extraction, recommandation barista fondée exclusivement sur vos données réelles, alertes actives et cartes synthétiques **Budget**, **Passport** et **Academy**.
- **Bibliothèque personnelle de cafés & paquets/lots** : distinction rigoureuse entre une fiche café (`coffees`, avec pays producteur et pays de torréfaction `roaster_country`) et les paquets/lots achetés (`coffee_bags`), rachat sans perte d'historique, recherche, filtres, favoris, photos sanitizées Pillow (suppression EXIF, WebP ≤ 5 Mo).
- **Gestion du matériel** : machines, moulins (historique des réglages propre à chaque moulin, sans comparaison arbitraire entre moulins) et accessoires (avec prix d'achat optionnel synchronisé avec Coffee Budget). Modifier ou supprimer un matériel n'altère jamais l'historique (snapshots + `SET NULL`).
- **Journal d'extraction & Chronomètre intégré** : modes Rapide, Avancé et Reproduction, pré-remplissage intelligent, tolérance totale aux données partielles (aucune division par zéro), calculs automatiques (ratio, débit moyen, coût direct & complet par tasse), déduction/réconciliation automatique du stock, lien direct avec les ateliers Coffee Academy, comparaison côte à côte, et chronomètre plein écran horodaté résistant à la mise en arrière-plan Safari iOS (WakeLock, haptique, son optionnel).
- **Évaluation gustative & Roue aromatique SVG** : notation /10, distinction acidité/amertume agréable vs désagréable, sensation en bouche et roue aromatique interactive originale à 12 familles avec intensités (1–3).

### Intelligence barista & Dial-in (100 % utilisable sans IA)
- **Moteur de règles barista déterministe** : recommandations explicables à une seule variable à la fois, fondées sur le goût avant toute norme arbitraire de temps ou ratio, respectueuses de votre matériel réel.
- **Module Dial-in guidé par paquet** : sessions dédiées avec itérations comparées côte à côte et promotion directe en recette de référence.
- **Coach Barista & IA optionnelle** : fonctionne sans clé API (mode déterministe) ou connecté à votre fournisseur choisi (**Ollama LAN**, OpenAI, Anthropic, Google Gemini, OpenRouter, API compatible OpenAI) avec chiffrement Fernet au repos, protection SSRF, test de connexion et quota mensuel.
- **Scan intelligent de paquet** : pré-remplissage assisté soumis au consentement explicite de l'utilisateur avec formulaire de validation manuelle.

### Coffee Budget, Coffee Passport & Coffee Academy (`v1.2.0`)
- **Coffee Budget (`/budget`)** : suivi des dépenses (grains, machines, moulins, accessoires, entretien, consommables, lait/ingrédients, autres) synchronisé automatiquement avec vos paquets et votre matériel, calcul exact `Decimal` du **coût direct par tasse** vs **coût complet avec amortissement matériel**, tableau de bord multi-périodes (semaine, mois, trimestre, année, personnalisé), graphiques Recharts, meilleur rapport qualité-prix, comparaison coffee shop personnalisable, rentabilisation du matériel avec hypothèses explicites, objectifs mensuels/annuels, alertes, prévision de fin de mois et exports CSV sécurisés.
- **Coffee Passport (`/passport`)** : carte interactive SVG sans service payant de 25 pays producteurs, fiches documentées bilingues (drapeau, histoire, régions, variétés, altitudes, traitements, tendances aromatiques non dogmatiques, terroir, récoltes, sources), carnet de tampons débloqués **uniquement par de vraies dégustations** (jamais un simple achat), 11 succès automatiques, distinction pays producteur / pays de torréfaction, croisement rapport qualité-prix avec Budget et recommandations intelligentes (déterministes + IA optionnelle sans produits commerciaux inventés).
- **Coffee Academy (`/academy`)** : parcours complet en **6 niveaux et 40 leçons** bilingues (Fondamentaux, Espresso, Boissons lactées, Méthodes douces, Science du café, Home Barista avancé) avec schémas techniques SVG, quiz multi-formats, 6 examens de fin de niveau avec attestations internes, répétition espacée (SM-2), gamification saine (XP, 6 rangs, 8 badges, objectif hebdomadaire d'étude optionnel), 6 ateliers pratiques reliés directement au journal d'extraction et tuteur pédagogique adapté à votre matériel réel.

### Progression personnelle & Entretien
- **Statistiques avancées, Profil gustatif & Wrapped annuel** : filtres multi-critères, consommation et dépenses réelles, écart-type de régularité, graphique radar gustatif transparent (taille d'échantillon `n` affichée) et rétrospective annuelle 100 % fondée sur les données réelles.
- **Carnet de recettes & Préparation guidée** : 15 recettes de départ bilingues FR/EN, recettes personnelles, conversion directe d'une extraction réussie, export JSON et mode **Préparation guidée** étape par étape avec chronomètre.
- **Carnet d'entretien du matériel** : rappels configurables par jours et/ou nombre d'extractions, journal d'opérations (sans inventer de procédure constructeur).
- **Découverte de cafés** : suggestions génériques d'origines/procédés expliquées + mode *Sortir de mes habitudes* + ajout en liste d'envies (aucun produit commercial inventé).

### Mobilité, Hors-ligne & Intégrations
- **PWA iPhone & Mode hors connexion (IndexedDB)** : installable sur Safari iOS et Android (`safe-area-inset`), enregistrement d'extractions hors connexion avec file d'attente dédupliquée (`clientId`) et synchronisation automatique au retour du réseau.
- **Portabilité totale (Import / Export)** : export CSV (extractions, cafés, dépenses budget, statistiques budget), JSON (recettes, export complet sans secrets) et import JSON validé non destructif avec confirmation explicite.
- **Notifications, Home Assistant & Partage** : alertes internes par catégorie, intégrations **ntfy** et **Webhooks** (anti-SSRF), capteur REST **Home Assistant** authentifié par jeton Bearer révocable, partage volontaire de recettes par lien lecture seule.
- **Bilingue FR / EN & Thèmes Clair / Sombre / Automatique**.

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

> **Permissions Linux/NAS** : si votre utilisateur hôte n'est pas `UID 1000`, définissez `BARISTAPP_UID=$(id -u)` et `BARISTAPP_GID=$(id -g)` dans `.env` (ou lancez `sudo chown -R 1000:1000 data`).

---

## Architecture & Stack

- **Conteneur unique non-root** : aucun serveur Node.js en production, aucun PostgreSQL ni Redis requis.
- **Backend** : Python 3.12, FastAPI, SQLAlchemy 2.0, SQLite en mode `WAL`, Alembic, Pillow, Argon2id, Fernet (`cryptography`).
- **Frontend** : React 19, TypeScript, Vite 6, Tailwind CSS v4, TanStack Query, Recharts (code-splitted), Lucide Icons, PWA + IndexedDB.
- **Persistance** : volume unique `/app/data` (`baristapp.db` + `uploads/`).

---

## Documentation

- [Guide d'installation (Local, Docker, Raspberry Pi 5 / Dockge, HTTPS & PWA iPhone)](docs/INSTALLATION.md)
- [Guide utilisateur](docs/USER_GUIDE.md)
- [Guide développeur](docs/DEVELOPER_GUIDE.md)
- [Architecture & Modèle de données](ARCHITECTURE.md)
- [Sécurité & Modèle de menace](SECURITY.md)
- [Documentation API REST](docs/API.md)
- [Intégrations (Offline, ntfy, Home Assistant, Balances Bluetooth)](docs/INTEGRATIONS.md)
- [Sauvegarde, Restauration & Retour arrière](docs/BACKUP_RESTORE.md)
- [Dépannage](docs/TROUBLESHOOTING.md)
- [Feuille de route](ROADMAP.md)
- [Changelog](CHANGELOG.md)

---

## Commandes de développement & tests

```bash
# Backend (Ruff + Pytest)
cd backend && .venv/bin/ruff check app tests && .venv/bin/pytest -v

# Frontend (TypeScript + Vitest + Build)
cd frontend && npm run typecheck && npm test && npm run build

# Lancer Backend (:8080) + Frontend (:5173) en développement local
./scripts/dev.sh

# Sauvegarde à chaud de la base SQLite WAL + uploads
./scripts/backup.sh ./data ./backups
```

---

## Licence

Distribué sous licence [MIT](LICENSE).