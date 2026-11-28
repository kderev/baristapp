## Résumé des changements
Décrivez brièvement l'objectif de cette Pull Request.

## Checklist qualité BaristApp
- [ ] Backend : `ruff check app tests` et `pytest` passent sans erreur
- [ ] Frontend : `npm run typecheck`, `npm test` et `npm run build` passent sans erreur
- [ ] Filtrage strict par `user_id` vérifié sur toutes les nouvelles routes API
- [ ] Aucun bouton non fonctionnel, aucune donnée fictive, bilingue FR/EN respecté
- [ ] Responsive vérifié sur mobile (`393×852`) et desktop (`1440×900`)
- [ ] Migration Alembic ajoutée si le schéma SQLite a évolué
