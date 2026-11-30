# Sauvegarde, Restauration et Mises à jour — BaristApp

Toutes les données utilisateur de **BaristApp** résident dans le volume persistant `/app/data` (`./data` sur l'hôte) :
- `/app/data/baristapp.db` (+ fichiers WAL temporaires `-wal` / `-shm`).
- `/app/data/uploads/` (photographies ré-encodées WebP sans EXIF).
- `/app/data/.secret_key` (clé générée automatiquement si `BARISTAPP_SECRET_KEY` n'est pas définie dans `.env`, utilisée pour signer les sessions et chiffrer les clés API IA / secrets webhook).

---

## 1. Créer une sauvegarde fiable (à chaud)

SQLite fonctionnant en mode **WAL**, il ne faut **pas** copier brutalement `baristapp.db` pendant une écriture sans utiliser l'API de sauvegarde SQLite. Utilisez le script fourni :

```bash
./scripts/backup.sh ./data ./backups
```

Ce script utilise `sqlite3.Connection.backup()` pour produire un instantané cohérent de la base ainsi qu'une archive `.tar.gz` contenant `baristapp.db` et `uploads/`. Par sécurité, les archives générées (via le script ou via l'interface admin) n'incluent pas `.secret_key` : sauvegardez votre variable `BARISTAPP_SECRET_KEY` (ou le fichier `data/.secret_key`) séparément dans un gestionnaire de secrets.

---

## 2. Restaurer une sauvegarde

```bash
# 1. Arrêter le conteneur
docker compose down

# 2. Archiver l'état actuel par sécurité
BACKUP_OLD="data.before_restore_$(date +%Y%m%d_%H%M%S)"
mv data "$BACKUP_OLD"
mkdir -p data

# 3. Extraire la sauvegarde
tar -xzf backups/baristapp_backup_YYYYMMDD_HHMMSSZ.tar.gz -C data

# 4. Conserver la clé de chiffrement si BARISTAPP_SECRET_KEY n'est pas définie dans .env
# (indispensable pour conserver l'accès aux clés API IA et secrets webhook chiffrés)
[ -f "$BACKUP_OLD/.secret_key" ] && cp -p "$BACKUP_OLD/.secret_key" data/.secret_key
sudo chown -R 1000:1000 data

# 5. Redémarrer BaristApp
docker compose up -d
```

---

## 3. Mise à jour et retour arrière (Rollback)

Avant toute mise à jour de version :
1. Exécutez `./scripts/backup.sh ./data ./backups`.
2. Récupérez la nouvelle version (`git pull`) puis reconstruisez :
   ```bash
   docker compose up -d --build
   ```
   Les migrations Alembic s'exécutent automatiquement et de façon contrôlée avant le démarrage d'Uvicorn.
3. En cas de problème, revenez au commit précédent (`git checkout <tag-precedent>`), restaurez la sauvegarde ci-dessus et relancez `docker compose up -d --build`.
