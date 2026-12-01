# Guide utilisateur — BaristApp (`v1.2.0`)

Bienvenue dans **BaristApp** (*« Votre café, sublimé. »*). Ce guide explique comment tirer le meilleur parti de l'application au quotidien, sur iPhone comme sur ordinateur.

---

## 1. Premier démarrage & Onboarding
1. Ouvrez BaristApp (`http://<serveur>:8096` ou votre URL HTTPS).
2. Créez le premier compte administrateur (aucun compte par défaut n'existe).
3. Suivez l'onboarding progressif en 4 étapes : profil barista, matériel initial (machine, porte-filtre, moulin), préférences aromatiques et résumé. Chaque étape facultative peut être passée et modifiée à tout moment dans **Profil & Paramètres** ou **Mon matériel**.

---

## 2. Gérer vos cafés et vos paquets (lots)
BaristApp distingue volontairement :
- **La fiche café** : nom, torréfacteur, origine productrice, pays de torréfaction (`roaster_country`), région, variété, procédé, altitude, notes annoncées et niveau de torréfaction.
- **Les paquets / lots (`coffee_bags`)** : date de torréfaction, poids, prix (synchronisé automatiquement avec **Coffee Budget**), stock restant et statut (`Actif`, `En stock`, `Terminé`, `Congelé`, `Liste d'envies`).

Lorsque vous rachetez le même café, ajoutez simplement un **nouveau paquet** depuis sa fiche : vous conservez tout votre historique d'extractions et vos réglages précédents tout en repartant sur un stock neuf.

---

## 3. Enregistrer une extraction en quelques secondes
- Ouvrez **Nouvelle extraction** (bouton central sur iPhone).
- Choisissez le mode **Rapide** (dose, rendement, durée, mouture, note) ou **Avancé** (préinfusion, température, pression, préparation galette, accessoires, type de boisson, coût lait/consommables, photo).
- Utilisez le **chronomètre intégré** (mode plein écran disponible) : choisissez votre convention de départ (*activation pompe*, *première goutte*, *fin de préinfusion*) et appliquez le temps en un geste.
- Ajoutez une **évaluation gustative** et sélectionnez vos arômes sur la **roue aromatique** (intensité 1 à 3).
- BaristApp calcule automatiquement le ratio, le débit moyen, le **coût direct par tasse** et le **coût complet amorti**, puis déduit la dose du paquet actif.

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

## 6. Coffee Budget (`/budget`)
- **Zéro double saisie** : vos paquets de café (`coffee_bags`) et vos équipements dotés d'un prix d'achat (`machines`, `grinders`, `accessories`) se synchronisent automatiquement dans le registre des dépenses.
- **Coût direct vs coût complet** : distinguez le coût des ingrédients d'une tasse (grains + lait + consommables) du coût complet intégrant l'amortissement matériel.
- **Économies & rentabilité** : personnalisez les prix moyens de vos boissons en coffee shop (y compris vos boissons sur mesure) pour estimer vos économies à domicile et le nombre de tasses nécessaires pour amortir votre machine ou votre moulin, avec toutes les hypothèses affichées en clair.
- **Objectifs & exports** : fixez un budget mensuel/annuel, suivez la prévision de fin de mois et exportez dépenses et statistiques en **CSV**.

---

## 7. Coffee Passport (`/passport`)
- **Carte interactive & fiches pays** : explorez 25 pays producteurs sur la carte de la ceinture du café (sans service payant) et consultez leurs fiches documentées (histoire, régions, variétés, altitudes, traitements, tendances aromatiques non dogmatiques et sources).
- **Tampons authentiques** : un tampon se débloque uniquement lors de votre **première extraction réelle** d'un café de cette origine (jamais lors d'un simple achat ; seuls les pays explicitement renseignés comptent pour les assemblages).
- **Succès, statistiques & recommandations** : débloquez 11 succès, comparez pays producteurs et pays de torréfaction, consultez le rapport qualité-prix par origine issu de Coffee Budget et ajoutez les origines recommandées à votre liste d'envies.

---

## 8. Coffee Academy (`/academy`)
- **6 niveaux, 40 leçons complètes** : progressez à votre rythme des fondamentaux jusqu'aux méthodes avancées avec schémas techniques, quiz variés, 6 examens de fin de niveau (attestations internes distinctes d'une certification professionnelle) et file de révision à répétition espacée (SM-2).
- **Ateliers pratiques connectés** : lancez un des 6 ateliers pratiques directement reliés à votre journal d'extraction (aucun second journal) et obtenez une analyse automatique de vos tirs.
- **Tuteur pédagogique** : posez vos questions à un tuteur conscient de votre matériel réel (ex. De'Longhi La Specialista Arte, Kingrinder K2), 100 % utilisable sans IA et enrichi si un fournisseur IA est activé.

---

## 9. Statistiques, Recettes, Entretien, Découverte & Intégrations
- **Statistiques (`/stats`)** : filtres multi-critères, régularité, radar gustatif transparent (taille d'échantillon `n` affichée) et **Wrapped annuel**.
- **Recettes (`/recipes`)** : 15 recettes de départ bilingues + vos recettes personnelles + **mode Préparation guidée** étape par étape avec chronomètre.
- **Entretien (`/maintenance`)** : planifiez vos rappels par nombre de jours et/ou nombre d'extractions selon les recommandations de votre constructeur.
- **Intégrations (`/integrations`)** : exports CSV/JSON, import JSON validé, alertes **ntfy** / **Webhooks** et capteur REST **Home Assistant**.
