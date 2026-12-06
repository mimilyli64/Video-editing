# Avancement du projet

> Si la session s'arrête : écrire « Continue » à Claude, qui relit ce fichier et reprend à la prochaine étape.

| Étape | Statut |
|---|---|
| 1. Architecture, modèle de données, arborescence | ✅ Terminée |
| 2. Design system + page d'accueil | ✅ Terminée |
| 3. Authentification, rôles, onboarding talents | ✅ Terminée |
| 4. Profils publics, portfolio, packs, recherche | ✅ Terminée |
| 5. Espace entreprise, favoris, castings, candidatures | ✅ Terminée |
| 6. Squad Builder, brief, matching, Univers | ⏳ Prochaine |
| 6 bis. Vitrine d'attraction, effets « waouh », modèle économique | ⬜ |
| 7. Messagerie, notifications, avis | ⬜ |
| 8. Back-office agence | ⬜ |
| 9. Multilingue + RTL, SEO, sécurité, performance | ⬜ |
| 10. Seeders, tests, README, déploiement, visuels | ⬜ |

## Décisions prises
- Nom de la plateforme : **Talent X** ; agence : **Talent X Agency** (modifiables dans `.env` : `PLATFORM_NAME`, `AGENCY_NAME`).
- Laravel 13 + Livewire 4 (Livewire 3 n'est pas compatible Laravel 13 ; l'API est la même).
- Polices auto-hébergées (paquets @fontsource) : aucune requête vers Google/Bunny Fonts (RGPD).
- Hero en CSS 3D + GSAP (pas de Three.js) : plus léger, meilleur score mobile.
- Authentification écrite sur mesure (Breeze n'est plus maintenu pour Laravel 13) : connexion, inscription talent / entreprise, vérification e-mail, mot de passe oublié, limitation des tentatives.
- Les e-mails ne bloquent jamais une action si le SMTP est mal configuré (erreur journalisée).
- Sans FFmpeg sur l'hébergement : miniature capturée par le navigateur, floutée côté serveur (GD) ; filigrane en calque CSS.
- Fiches talents (entreprises validées) : nom affiché « Catégorie #CODE » ; aucune coordonnée transmise au navigateur (liste blanche `TalentPublicResource`). Bouton unique « Je veux ce créateur » → demande transmise à l’agence.
- Pages catégories publiques (SEO) : compteurs, fourchettes de prix réelles, cartes floutées — jamais de profil identifiable.
- Entreprise en attente : espace d'attente actif (progression, cartes floutées, Best of, rappel, WhatsApp agence). Elle peut préparer un casting : statut « pending », publié à la validation du compte (**à faire à l'étape 8** : la validation admin passe ses castings en « open »).
- Castings : le talent ne voit jamais le nom de la marque (seulement « Marque · secteur ») ; descriptions et messages passent par le filtre anti-coordonnées.
- Kanban : « Retenue » crée automatiquement une demande traitée par l'agence (devis, mission).
- `MatchingService` créé dès l'étape 5 (castings triés par compatibilité côté talent) ; il sera enrichi à l'étape 6.
