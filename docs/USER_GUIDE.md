# Guide utilisateur — BaristApp (`v1.0.0`)

Bienvenue dans **BaristApp** (*« Votre café, sublimé. »*). Ce guide explique comment tirer le meilleur parti de l'application au quotidien, sur iPhone comme sur ordinateur.

---

## 1. Premier démarrage & Onboarding
1. Ouvrez BaristApp (`http://<serveur>:8096` ou votre URL HTTPS).
2. Créez le premier compte administrateur (aucun compte par défaut n'existe).
3. Suivez l'onboarding progressif en 4 étapes : profil barista, matériel initial (machine, porte-filtre, moulin), préférences aromatiques et résumé. Chaque étape facultative peut être passée et modifiée à tout moment dans **Profil & Paramètres** ou **Mon matériel**.

---

## 2. Gérer vos cafés et vos paquets (lots)
BaristApp distingue volontairement :
- **La fiche café** : nom, torréfacteur, origine, région, variété, procédé, altitude, notes annoncées et niveau de torréfaction.
- **Les paquets / lots (`coffee_bags`)** : date de torréfaction, poids, prix, stock restant et statut (`Actif`, `En stock`, `Terminé`, `Congelé`, `Liste d'envies`).

Lorsque vous rachetez le même café, ajoutez simplement un **nouveau paquet** depuis sa fiche : vous conservez tout votre historique d'extractions et vos réglages précédents tout en repartant sur un stock neuf.

---

## 3. Enregistrer une extraction en quelques secondes
- Ouvrez **Nouvelle extraction** (bouton central sur iPhone).
- Choisissez le mode **Rapide** (dose, rendement, durée, mouture, note) ou **Avancé** (préinfusion, température, pression, préparation galette, accessoires, photo).
- Utilisez le **chronomètre intégré** (mode plein écran disponible) : choisissez votre convention de départ (*activation pompe*, *première goutte*, *fin de préinfusion*) et appliquez le temps en un geste.
- Ajoutez une **évaluation gustative** et sélectionnez vos arômes sur la **roue aromatique** (intensité 1 à 3).
- BaristApp calcule automatiquement le ratio, le débit moyen, le coût estimé et déduit la dose du paquet actif.

> **Hors connexion** : si votre téléphone perd momentanément le réseau, l'extraction est stockée localement (IndexedDB) et synchronisée automatiquement dès le retour de la connexion.

---

## 4. Affiner un café (Dial-in & Recommandations)
- Après chaque extraction évaluée, BaristApp propose **un seul ajustement prioritaire** via son moteur déterministe (100 % sans IA), fondé sur le goût observé avant toute durée arbitraire.
- Pour régler un nouveau paquet méthodiquement, ouvrez **Dial-in**, démarrez une session dédiée au paquet, comparez vos itérations côte à côte, puis **promouvez** votre meilleure extraction en recette de référence.

---

## 5. Coach Barista & IA optionnelle
- Le **Coach Barista** (`/coach`) répond à vos questions à partir de votre matériel, de vos cafés et de vos extractions réelles.
- **Sans clé API**, il fonctionne immédiatement en mode déterministe.
- Si vous souhaitez l'enrichir avec un modèle local (**Ollama** sur votre réseau local) ou distant (**OpenAI**, **Anthropic**, **Google Gemini**, **OpenRouter**, **API compatible OpenAI**), configurez votre fournisseur dans **Profil & Paramètres**. Vos clés API sont chiffrées au repos et vous pouvez désactiver l'IA en un clic.

---

## 6. Progression, Recettes, Academy, Entretien & Découverte
- **Statistiques (`/stats`)** : filtres multi-critères, dépenses, régularité, radar gustatif transparent (taille d'échantillon `n` affichée) et **Wrapped annuel**.
- **Recettes (`/recipes`)** : 15 recettes de départ bilingues + vos recettes personnelles + **mode Préparation guidée** étape par étape avec chronomètre.
- **Barista Academy (`/academy`)** : cours Débutant / Intermédiaire / Avancé, quiz interactifs et suggestions liées aux défauts gustatifs observés.
- **Entretien (`/maintenance`)** : planifiez vos rappels par nombre de jours et/ou nombre d'extractions (backflush, détartrage, nettoyage moulin…) selon les recommandations de votre constructeur.
- **Découverte (`/discovery`)** : explorez des pistes d'origines/procédés adaptées à vos goûts ou sortez de vos habitudes, puis enregistrez-les en liste d'envies.

---

## 7. Exports, Alertes & Home Assistant
Rendez-vous dans **Intégrations (`/integrations`)** pour :
- Télécharger vos données en **CSV** ou **JSON** et importer une sauvegarde JSON.
- Configurer des alertes via **ntfy** ou **Webhooks**.
- Générer un jeton lecture seule pour connecter **Home Assistant** (capteur REST prêt à copier).
