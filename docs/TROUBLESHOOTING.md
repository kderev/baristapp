# Dépannage — BaristApp

## 1. Erreur de permissions sur `/app/data` au démarrage Docker
Le conteneur s'exécute en tant qu'utilisateur non-root (`UID 1000`, `GID 1000`).
Si `./data` a été créé par `root`, corrigez les droits sur l'hôte :

```bash
mkdir -p ./data
sudo chown -R 1000:1000 ./data
docker compose restart
```

## 2. Impossible de rester connecté après login (cookie refusé)
Si vous accédez à BaristApp en **HTTP** (ex. `http://192.168.1.50:8096`) sans HTTPS, vérifiez que `BARISTAPP_COOKIE_SECURE=false` est bien défini dans `.env`.
Passez `BARISTAPP_COOKIE_SECURE=true` uniquement lorsque vous utilisez un reverse proxy **HTTPS**.

## 3. Le Service Worker ou le maintien d'écran (WakeLock) ne s'active pas sur iPhone
Safari iOS exige un **contexte sécurisé HTTPS** (certificat valide) pour activer le Service Worker PWA et l'API WakeLock. En HTTP local, le chronomètre reste 100 % fonctionnel grâce au calcul par horodatages (`Date.now()`).

## 4. Consulter les journaux du conteneur
```bash
docker compose logs -f --tail=100 baristapp
```
