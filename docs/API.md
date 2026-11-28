# Documentation API — BaristApp (`/api/v1`)

Une documentation OpenAPI interactive est disponible sur votre instance locale à l'adresse `/docs` (Swagger UI) et `/openapi.json`.

## Authentification & CSRF
- Les sessions utilisent un cookie `HttpOnly` (`baristapp_session`, `SameSite=Lax`).
- Toutes les requêtes mutantes (`POST`, `PUT`, `PATCH`, `DELETE`) sur les routes protégées requièrent l'en-tête HTTP :
  ```http
  X-CSRF-Token: <csrf_token renvoyé par /auth/bootstrap, /auth/login ou /auth/me>
  ```
- Toutes les ressources sont filtrées côté serveur par `user_id`.

## Routes principales (`v0.1.0`)

| Domaine | Méthode & Chemin | Description |
| :--- | :--- | :--- |
| **Santé** | `GET /api/v1/health` | Vérifie la disponibilité de l'API et de SQLite |
| **Auth** | `GET /api/v1/auth/status` | État d'initialisation, d'inscription et de session |
| | `POST /api/v1/auth/bootstrap` | Création unique du 1er administrateur (si 0 compte) |
| | `POST /api/v1/auth/login` | Connexion par e-mail + mot de passe |
| | `POST /api/v1/auth/logout` | Révocation de la session courante |
| | `GET /api/v1/auth/me` | Session courante + jeton CSRF |
| | `DELETE /api/v1/auth/account` | Suppression irréversible du compte et des données |
| **Profil** | `GET/PATCH /api/v1/profile` | Lecture / mise à jour du profil barista |
| | `POST /api/v1/profile/onboarding` | Finalisation onboarding + matériel initial optionnel |
| **Dashboard** | `GET /api/v1/dashboard/today` | Résumé quotidien fondé uniquement sur les données réelles |
| **Matériel** | `GET/POST /api/v1/equipment/machines` | Liste / création de machines |
| | `PATCH/DELETE /api/v1/equipment/machines/{id}` | Mise à jour / archivage / suppression (historique préservé) |
| | `GET/POST /api/v1/equipment/grinders` | Liste / création de moulins |
| | `GET /api/v1/equipment/grinders/{id}/settings-history` | Historique des réglages de mouture de ce moulin |
| | `GET/POST/PATCH/DELETE /api/v1/equipment/accessories` | Gestion des accessoires |
| **Cafés** | `GET/POST /api/v1/coffees` | Liste filtrable/triable et création (avec lot initial optionnel) |
| | `GET/PATCH/DELETE /api/v1/coffees/{id}` | Fiche café détaillée (suppression sans perte d'extractions) |
| | `POST /api/v1/coffees/{id}/bags` | Ajout d'un nouveau paquet / lot (rachat) |
| | `PATCH/DELETE /api/v1/coffees/bags/{bag_id}` | Mise à jour stock / statut / suppression d'un lot |
| **Extractions** | `GET /api/v1/extractions/prefill` | Pré-remplissage intelligent (sans copier la mouture entre moulins) |
| | `GET /api/v1/extractions/compare?ids=...` | Comparaison côte à côte de 2 à 6 extractions |
| | `GET/POST /api/v1/extractions` | Historique filtrable et création (calculs + déduction stock) |
| | `GET/PATCH/DELETE /api/v1/extractions/{id}` | Détail, édition (réconciliation stock), suppression |
| | `PUT /api/v1/extractions/{id}/tasting` | Évaluation gustative & roue aromatique |
| | `POST /api/v1/extractions/{id}/duplicate` | Duplication rapide d'une extraction |
| **Uploads** | `POST /api/v1/uploads` | Upload d'image (≤ 5 Mo, validation Pillow, WebP sans EXIF) |
| | `GET/DELETE /api/v1/uploads/{file_id}` | Lecture / suppression réservée au propriétaire |
