# Sécurité et Modèle de Menace — BaristApp

La sécurité est intégrée dès la conception de **BaristApp** (`baristapp`), conformément à un usage auto-hébergé sur réseau local (NAS / Raspberry Pi) potentiellement exposé derrière un reverse proxy HTTPS.

---

## 1. Principes de sécurité appliqués

### Authentification & Gestion des sessions
- **Aucun compte par défaut** : lors du premier démarrage sur une base vide, seul le flux de création du premier compte (rôle `admin`) est actif. Une fois un compte créé, l'endpoint d'inscription publique peut être désactivé via `BARISTAPP_ALLOW_REGISTRATION=false` (activé/désactivé par l'administrateur).
- **Hachage des mots de passe** : **Argon2id** (`argon2-cffi`) avec paramètres sécurisés et sel unique par utilisateur.
- **Sessions côté serveur** : jeton aléatoire cryptographique (`secrets.token_urlsafe(32)`) stocké en cookie `HttpOnly`, `SameSite=Lax`, `Secure` activé automatiquement en production HTTPS (`BARISTAPP_COOKIE_SECURE=true` par défaut derrière reverse proxy HTTPS, configurable en `false` pour tests HTTP locaux). Seul le hash SHA-256 du jeton est enregistré en base (`user_sessions`).
- **Protection CSRF** : toute requête mutante (`POST`, `PUT`, `PATCH`, `DELETE`) authentifiée par cookie exige le header `X-CSRF-Token` correspondant au jeton CSRF lié à la session.
- **Limitation de débit (Rate limiting)** : limitation en mémoire des tentatives de connexion/inscription par IP pour freiner le brute-force.

### Contrôle d'accès & Isolation des données
- Chaque ressource utilisateur (`machines`, `grinders`, `accessories`, `coffees`, `coffee_bags`, `extractions`, `tasting_evaluations`, fichiers uploadés) est systématiquement filtrée par `user_id == current_user.id` côté serveur.
- Aucun accès aux données d'un autre utilisateur n'est possible via énumération d'UUID ou modification de paramètres.
- Suppression de compte : l'utilisateur peut supprimer définitivement son compte et toutes ses données associées (cascade DB + suppression des images sur disque).

### Validation des entrées & Protection des données
- **Validation stricte** : schémas Pydantic v2 sur toutes les entrées API (longueurs, plages numériques, énumérations, URLs limitées à `http://` et `https://`).
- **Injections SQL** : requêtes exclusivement paramétrées via SQLAlchemy ORM.
- **XSS** : rendu React échappé par défaut, aucun `dangerouslySetInnerHTML`, en-têtes de sécurité HTTP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Content-Security-Policy` stricte).
- **Téléversement d'images** :
  - Taille maximale stricte (5 Mo par défaut).
  - Vérification du contenu réel par Pillow (pas uniquement l'extension ou le header `Content-Type`).
  - Ré-encodage systématique en WebP/JPEG propre dans un chemin généré aléatoirement (UUID), ce qui **supprime toutes les métadonnées EXIF** (localisation GPS, modèle de téléphone, etc.) et neutralise les payloads polyglottes.
  - Les fichiers uploadés sont servis uniquement à leur propriétaire authentifié via un endpoint contrôlé (`/api/v1/uploads/{file_id}`), jamais via un répertoire public non authentifié.

### Confidentialité, IA & SSRF (Phases 2+)
- **Zéro télémétrie** : aucune donnée n'est transmise à un service tiers sans action explicite de l'utilisateur.
- **IA désactivée par défaut** : aucun appel réseau sortant n'est effectué tant que l'utilisateur n'a pas explicitement configuré un fournisseur IA.
- **Protection des clés API** : les clés API de fournisseurs IA (Phase 2) seront chiffrées au repos (Fernet / AES) avec une clé dérivée de `BARISTAPP_SECRET_KEY`, jamais renvoyées en clair à l'interface et jamais stockées dans le cache du Service Worker.
- **Protection SSRF** : validation des URLs des fournisseurs IA personnalisés et webhooks (refus des schémas non HTTP(S), contrôle explicite des hôtes autorisés pour Ollama sur le LAN).
- **Sorties IA non fiables** : les réponses de modèles de langage ne peuvent jamais exécuter de code ou de commande système, ni modifier les données utilisateur sans validation explicite.

### Sécurité du conteneur Docker
- Exécution en tant qu'utilisateur **non-root** (`baristapp`, UID/GID `1000`).
- Capacités Linux minimales (`cap_drop: [ALL]`), `security_opt: [no-new-privileges:true]`.
- Aucun montage du socket Docker, aucun montage inutile du système hôte : seul `/app/data` est monté en lecture/écriture.

---

## 2. Modèle de menace et risques résiduels

| Menace | Mesure d'atténuation | Risque résiduel |
| :--- | :--- | :--- |
| Compromission du mot de passe | Argon2id + rate-limiting login + sessions révocables | Mot de passe faible choisi par l'utilisateur (exigence minimale de 10 caractères imposée) |
| Interception sur le réseau | Recommandation HTTPS via reverse proxy (Caddy/Traefik/Nginx Proxy Manager) | Si déployé en HTTP pur sur un LAN non fiable, les cookies peuvent être interceptés (documenter l'activation HTTPS) |
| Perte de données (carte SD / SSD NAS) | SQLite WAL + procédure de sauvegarde documentée | L'utilisateur reste responsable de planifier ses sauvegardes externes hors du NAS |
| Déni de service local (uploads / requêtes) | Limite de taille de fichier 5 Mo + rate-limit login | Un reverse proxy en amont est recommandé si l'instance est exposée sur Internet |
| Exposition accidentelle du fichier `.env` | `.env` ignoré par Git et `.dockerignore`, génération de secret documentée | L'utilisateur doit sécuriser les permissions de son dossier Dockge |

---

## 3. Signalement de vulnérabilité

Si le projet est publié en open source, les vulnérabilités devront être signalées en privé via les GitHub Security Advisories plutôt que par issue publique.
