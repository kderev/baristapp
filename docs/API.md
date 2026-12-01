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

## Endpoints disponibles (`v1.2.0`)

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
| **Dashboard** | `GET /api/v1/dashboard/today` | Résumé quotidien + synthèses Budget, Passport & Academy |
| **Matériel** | `GET/POST /api/v1/equipment/machines` | Liste / création de machines (synchro Budget si prix saisi) |
| | `PATCH/DELETE /api/v1/equipment/machines/{id}` | Mise à jour / archivage / suppression (historique préservé) |
| | `GET/POST /api/v1/equipment/grinders` | Liste / création de moulins (synchro Budget si prix saisi) |
| | `GET /api/v1/equipment/grinders/{id}/settings-history` | Historique des réglages propre à ce moulin |
| | `GET/POST/PATCH/DELETE /api/v1/equipment/accessories` | Gestion des accessoires (synchro Budget si prix saisi) |
| **Cafés & Lots** | `GET/POST /api/v1/coffees` | Liste filtrable/triable et création (`origin_country`, `roaster_country`) |
| | `GET/PATCH/DELETE /api/v1/coffees/{id}` | Fiche café détaillée (suppression sans perte d'extractions) |
| | `POST /api/v1/coffees/{id}/bags` | Ajout d'un nouveau paquet / lot (synchro Budget si prix saisi) |
| | `PATCH/DELETE /api/v1/coffees/bags/{bag_id}` | Mise à jour stock / statut / suppression d'un lot |
| **Extractions** | `GET /api/v1/extractions/prefill` | Pré-remplissage intelligent (sans copier la mouture entre moulins) |
| | `GET /api/v1/extractions/compare?ids=...` | Comparaison côte à côte de 2 à 6 extractions |
| | `GET/POST /api/v1/extractions` | Historique filtrable et création (ratio, coût direct/complet, stock, atelier Academy) |
| | `GET/PATCH/DELETE /api/v1/extractions/{id}` | Détail, édition (réconciliation stock & coût), suppression |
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
| **Coffee Budget** | `GET /api/v1/budget/dashboard` | Tableau de bord financier (périodes, coûts/tasse, café vs maison, ROI, prévisions) |
| | `GET/POST /api/v1/budget/expenses` | Registre filtrable des dépenses et création |
| | `PATCH/DELETE /api/v1/budget/expenses/{id}` | Modification / suppression d'une dépense |
| | `POST /api/v1/budget/sync-catalog` | Synchronisation à la demande des paquets et équipements existants |
| | `GET/PUT /api/v1/budget/settings` | Budgets mensuel/annuel, prix coffee shop, objectifs, amortissement |
| | `GET /api/v1/budget/history` | Historique mensuel des budgets et réalisations |
| | `GET /api/v1/budget/export/expenses.csv` | Export CSV sécurisé des dépenses |
| | `GET /api/v1/budget/export/stats.csv` | Export CSV sécurisé du récapitulatif financier |
| **Coffee Passport** | `GET /api/v1/passport/overview` | Carte 25 pays, tampons, 11 succès, stats producteur/torréfacteur & coût/origine |
| | `GET /api/v1/passport/countries/{code}` | Fiche détaillée bilingue d'un pays producteur + cafés dégustés |
| | `GET /api/v1/passport/recommendations` | Recommandations d'origines (déterministe ou `use_ai=true`) |
| | `POST /api/v1/passport/wishlist` | Ajout d'une origine recommandée en liste d'envies (`coffees`) |
| **Coffee Academy** | `GET /api/v1/academy/overview` | Parcours complet 6 niveaux / 40 leçons, XP, rang, badges, révisions SM-2, ateliers |
| | `GET /api/v1/academy/lessons` | Liste compatible de toutes les leçons + suggestions selon défauts |
| | `GET /api/v1/academy/lessons/{slug}` | Contenu détaillé d'une leçon (cours, schémas, quiz, références) |
| | `POST /api/v1/academy/lessons/{slug}/submit-quiz` | Soumission de quiz (scoring, XP, planification SM-2) |
| | `POST /api/v1/academy/levels/{level}/exam` | Passage de l'examen de fin de niveau & attestation interne |
| | `GET/POST /api/v1/academy/exercises/{id}/start` | Démarrage / suivi d'un atelier pratique relié aux extractions réelles |
| | `POST /api/v1/academy/exercises/{id}/complete` | Validation d'un atelier avec analyse automatique des tirs liés |
| | `PUT /api/v1/academy/settings` | Objectif hebdomadaire d'étude optionnel |
| | `POST /api/v1/academy/tutor/ask` | Tuteur pédagogique adapté au matériel (déterministe + IA optionnelle) |
| **Statistiques** | `GET /api/v1/stats/overview` | Statistiques filtrables (période, méthode, café, matériel) |
| | `GET /api/v1/stats/taste-profile` | Profil gustatif radar transparent (avec taille d'échantillon `n`) |
| | `GET /api/v1/stats/wrapped` | Bilan annuel Wrapped 100 % fondé sur les données réelles |
| **Recettes** | `GET/POST /api/v1/recipes` | Bibliothèque de départ (15 recettes) + recettes personnelles |
| | `PATCH/DELETE /api/v1/recipes/{id}` | Modification / suppression d'une recette personnelle |
| | `POST /api/v1/recipes/from-extraction/{id}` | Conversion d'une extraction réussie en recette |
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
