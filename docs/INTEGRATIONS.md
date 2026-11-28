# Intégrations, Hors-ligne, Notifications et Contraintes Plateformes — BaristApp

Ce document détaille les intégrations facultatives de **BaristApp** ainsi que les contraintes techniques réelles des navigateurs (en particulier Safari sur iOS).

---

## 1. Mode hors connexion & Synchronisation (PWA + IndexedDB)
- **Données locales stockées** : file d'attente d'extractions enregistrées hors connexion (avec UUID `clientId` pour la déduplication) et cache de lecture non sensible (cafés, recettes).
- **Sécurité** : aucun mot de passe, cookie de session, jeton CSRF ou clé API n'est jamais mis en cache dans IndexedDB ni dans le Service Worker.
- **Reprise** : dès le retour de la connexion (`online`), BaristApp synchronise automatiquement la file locale et affiche un indicateur explicite tant que des extractions restent en attente.

---

## 2. Home Assistant (Capteur REST & Webhooks)
BaristApp propose une intégration **en lecture seule** sécurisée par jeton Bearer dédié (généré dans *Intégrations*, stocké uniquement sous forme de hash HMAC-SHA256) :
- Endpoint : `GET /api/v1/integrations/home-assistant/summary`
- Données exposées : `active_coffee`, `active_coffee_roaster`, `remaining_weight_g`, `shots_today`, `total_shots`, `due_maintenance_count`.
- **Sécurité électrique** : BaristApp n'automatise jamais l'allumage ou le pilotage électrique d'une machine à café.

---

## 3. Notifications & Contraintes iOS
- **Notifications internes** : disponibles sur tous les appareils (stock faible, entretien dû, session de dial-in active), désactivables par catégorie.
- **ntfy & Webhooks** : pris en charge avec validation anti-SSRF (autorisant explicitement le LAN local pour un serveur `ntfy` ou Home Assistant auto-hébergé, tout en bloquant les adresses de métadonnées cloud `169.254.169.254`).
- **Limites Safari iOS Web Push** : sur iOS (16.4+), les notifications Web Push nécessitent impérativement que la PWA soit **installée sur l'écran d'accueil** et servie en **HTTPS avec certificat valide**. Pour des notifications push fiables sur iPhone en réseau local, l'intégration **ntfy** ou **Home Assistant Companion** constitue l'alternative la plus simple et robuste.

---

## 4. Étude des balances Bluetooth (Contraintes Safari iOS)
- L'API **Web Bluetooth** est disponible dans Chrome/Edge/Brave sur macOS, Android et Linux, mais **n'est pas supportée par Safari sur iOS / iPadOS** (y compris dans les PWA installées).
- Les protocoles BLE couramment documentés dans la communauté café (ex. Acaia, Felicita, Decent Scale, Bookoo Mini Scale) utilisent des services GATT propriétaires ou communautaires.
- **Recommandation d'architecture honnête** : ne pas promettre une compatibilité Bluetooth universelle dans le navigateur iPhone. Pour une future prise en charge iPhone fiable, deux voies propres existent :
  1. Une passerelle légère locale (ESP32 ou Raspberry Pi BLE → webhook/WebSocket vers BaristApp).
  2. Une application compagnon native iOS utilisant CoreBluetooth.

---

## 5. Formats d'importation et d'exportation
- `GET /api/v1/data/export/extractions.csv` : CSV UTF-8 BOM (compatible Excel / Numbers).
- `GET /api/v1/data/export/coffees.csv` : CSV UTF-8 BOM.
- `GET /api/v1/data/export/recipes.json` : format `baristapp-recipes-v1`.
- `GET /api/v1/data/export/full.json` : format `baristapp-export-v1` (sans aucun secret ni hash de mot de passe).
- `POST /api/v1/data/import/full` : fusion non destructive avec déduplication et confirmation explicite (`confirm_merge: true`).
