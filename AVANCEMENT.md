# Avancement du projet

> Si la session s'arrête : écrire « Continue » à Claude, qui relit ce fichier et reprend à la prochaine étape.

| Étape | Statut |
|---|---|
| 1. Architecture, modèle de données, arborescence | ✅ Terminée |
| 2. Design system + page d'accueil | ⏳ Prochaine |
| 3. Authentification, rôles, onboarding talents | ⬜ |
| 4. Profils publics, portfolio, packs, recherche | ⬜ |
| 5. Espace entreprise, favoris, castings, candidatures | ⬜ |
| 6. Squad Builder, brief, matching, Univers | ⬜ |
| 6 bis. Vitrine d'attraction, effets « waouh », modèle économique | ⬜ |
| 7. Messagerie, notifications, avis | ⬜ |
| 8. Back-office agence | ⬜ |
| 9. Multilingue + RTL, SEO, sécurité, performance | ⬜ |
| 10. Seeders, tests, README, déploiement, visuels | ⬜ |

## Décisions prises
- Nom de la plateforme : **Talent X** ; agence : **Talent X Agency** (modifiables dans `.env` : `PLATFORM_NAME`, `AGENCY_NAME`).
- Laravel 13 + Livewire 4 (Livewire 3 n'est pas compatible Laravel 13 ; l'API est la même).
