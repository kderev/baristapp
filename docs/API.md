# Documentation API — BaristApp (`/api/v1`)

Une documentation OpenAPI interactive est disponible sur votre instance locale à l'adresse `/docs` (Swagger UI) et `/openapi.json`.

## Authentification & Sécurité
- Les sessions navigateur utilisent un cookie `HttpOnly` (`baristapp_session`, `SameSite=Lax`).
- Toutes les requêtes mutantes (`POST`, `PUT`, `PATCH`, `DELETE`) sur les routes protégées requièrent l'en-tête HTTP :
  ```http
  X-CSRF-Token: <csrf_token renvoyé par /auth/bootstrap, /auth/login ou /auth/me>
  ```
- Toutes les ressources privées sont filtrées côté serveur par `user_id`.
- La route Home Assistant `GET /api/v1/integrations/home-assistant/summary` utilise un jeton dédié `Authorization: Bearer <token>` en lecture seule.

---

## Endpoints disponibles (`v1.0.0`)

| Domaine | Méthode & Chemin | Description |
| :--- | :--- | :--- |
| **Santé** | `GET /api/v1/health` | Disponibilité de l'API, version et vérification SQLite |
| **Auth** | `GET /api/v1/auth/status` | État d'initialisation, d'inscription et de session |
| | `POST /api/v1/auth/bootstrap` | Création unique du 1er compte administrateur |
| | `POST /api/v1/auth/login` / `logout` | Connexion / révocation de session |
| | `GET /api/v1/auth/me` | Session courante + jeton CSRF |
| | `DELETE /api/v1/auth/account` | Suppression irréversible du compte et des données |
| **Profil** | `GET/PATCH /api/v1/profile` | Lecture / mise à jour du profil barista |
| | `POST /api/v1/profile/onboarding` | Finalisation onboarding + matériel initial optionnel |
| **Dashboard** | `GET /api/v1/dashboard/today` | Résumé quotidien fondé uniquement sur les données réelles |
| **Matériel** | `GET/POST /api/v1/equipment/machines` | Liste / création de machines |
| | `PATCH/DELETE /api/v1/equipment/machines/{id}` | Mise à jour / archivage / suppression (historique préservé) |
| | `GET/POST /api/v1/equipment/grinders` | Liste / création de moulins |
| | `GET /api/v1/equipment/grinders/{id}/settings-history` | Historique des réglages propre à ce moulin |
| | `GET/POST/PATCH/DELETE /api/v1/equipment/accessories` | Gestion des accessoires |
| **Cafés & Lots** | `GET/POST /api/v1/coffees` | Liste filtrable/triable et création (avec lot initial optionnel) |
| | `GET/PATCH/DELETE /api/v1/coffees/{id}` | Fiche café détaillée (suppression sans perte d'extractions) |
| | `POST /api/v1/coffees/{id}/bags` | Ajout d'un nouveau paquet / lot (rachat) |
| | `PATCH/DELETE /api/v1/coffees/bags/{bag_id}` | Mise à jour stock / statut / suppression d'un lot |
| **Extractions** | `GET /api/v1/extractions/prefill` | Pré-remplissage intelligent (sans copier la mouture entre moulins) |
| | `GET /api/v1/extractions/compare?ids=...` | Comparaison côte à côte de 2 à 6 extractions |
| | `GET/POST /api/v1/extractions` | Historique filtrable et création (calculs + déduction stock) |
| | `GET/PATCH/DELETE /api/v1/extractions/{id}` | Détail, édition (réconciliation stock), suppression |
| | `PUT /api/v1/extractions/{id}/tasting` | Évaluation gustative & roue aromatique |
| | `POST /api/v1/extractions/{id}/duplicate` | Duplication rapide d'une extraction |
| | `GET /api/v1/extractions/{id}/recommendation` | Recommandation barista déterministe (100 % sans IA) |
| **Dial-in** | `GET/POST /api/v1/dial-in/sessions` | Liste / création d'une session dial-in par paquet |
| | `GET/PATCH/DELETE /api/v1/dial-in/sessions/{id}` | Détail, clôture, suppression d'une session |
| | `POST /api/v1/dial-in/sessions/{id}/steps` | Ajout d'une itération reliée à une extraction |
| | `POST /api/v1/dial-in/sessions/{id}/promote` | Promotion d'une itération en recette de référence |
| **Coach & IA** | `GET/PUT /api/v1/ai/config` | Configuration du fournisseur IA optionnel (clés chiffrées Fernet) |
| | `POST /api/v1/ai/test-connection` | Test de connexion au fournisseur configuré |
| | `GET/POST/DELETE /api/v1/ai/conversations` | Historique des conversations du Coach Barista |
| | `POST /api/v1/ai/coach/ask` | Question au Coach (repli déterministe si aucune IA active) |
| | `POST /api/v1/ai/scan-bag` | Scan photo de paquet (consentement explicite requis) |
| **Statistiques** | `GET /api/v1/stats/overview` | Statistiques filtrables (période, méthode, café, matériel) |
| | `GET /api/v1/stats/taste-profile` | Profil gustatif radar transparent (avec taille d'échantillon `n`) |
| | `GET /api/v1/stats/wrapped` | Bilan annuel Wrapped 100 % fondé sur les données réelles |
| **Recettes** | `GET/POST /api/v1/recipes` | Bibliothèque de départ (15 recettes) + recettes personnelles |
| | `PATCH/DELETE /api/v1/recipes/{id}` | Modification / suppression d'une recette personnelle |
| | `POST /api/v1/recipes/from-extraction/{id}` | Conversion d'une extraction réussie en recette |
| **Academy** | `GET /api/v1/academy/lessons` | Leçons bilingues (Débutant / Intermédiaire / Avancé) + recommandations selon défauts |
| | `POST /api/v1/academy/lessons/{slug}/progress` | Enregistrement de complétion et score de quiz |
| **Entretien** | `GET/POST /api/v1/maintenance/schedules` | Rappels par jours et/ou nombre d'extractions |
| | `PATCH/DELETE /api/v1/maintenance/schedules/{id}` | Mise à jour / suppression d'une échéance |
| | `GET/POST /api/v1/maintenance/logs` | Journal des opérations effectuées |
| **Découverte** | `GET /api/v1/discovery/suggestions` | Suggestions génériques d'origines/procédés + mode exploration |
| | `POST /api/v1/discovery/wishlist` | Ajout direct en liste d'envies (`coffees`) |
| **Import/Export** | `GET /api/v1/data/export/extractions.csv` | Export CSV des extractions |
| | `GET /api/v1/data/export/coffees.csv` | Export CSV des cafés et lots |
| | `GET /api/v1/data/export/recipes.json` | Export JSON des recettes personnelles |
| | `GET /api/v1/data/export/full.json` | Export JSON complet de l'utilisateur (sans secrets) |
| | `POST /api/v1/data/import/full` | Import JSON validé non destructif (`confirm_merge=true`) |
| **Intégrations** | `GET /api/v1/integrations/notifications` | Alertes actives par catégorie |
| | `GET/PUT /api/v1/integrations/preferences` | Préférences ntfy, webhooks et catégories d'alertes |
| | `POST /api/v1/integrations/test-ntfy` / `test-webhook` | Envoi d'une notification de test (anti-SSRF) |
| | `POST/DELETE /api/v1/integrations/home-assistant/token` | Génération / révocation du jeton Home Assistant |
| | `GET /api/v1/integrations/home-assistant/summary` | Capteur REST Home Assistant (`Authorization: Bearer`) |
| | `POST/DELETE /api/v1/integrations/recipes/{id}/share` | Création / révocation d'un lien public lecture seule |
| | `GET /api/v1/integrations/shared-recipes/{token}` | Consultation publique d'une recette partagée |
| **Uploads** | `POST /api/v1/uploads` | Upload d'image (≤ 5 Mo, Pillow WebP sans EXIF) |
| | `GET/DELETE /api/v1/uploads/{file_id}` | Lecture / suppression réservée au propriétaire |
