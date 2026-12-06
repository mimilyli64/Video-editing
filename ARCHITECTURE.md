# Architecture — Talent X (by Talent X Agency)

## 1. Vue d'ensemble

| Couche | Choix | Pourquoi |
|---|---|---|
| Backend | Laravel 13, PHP 8.3 | Dernière version stable, compatible Hostinger (PHP 8.3 sélectionnable dans hPanel) |
| Base | MySQL / MariaDB (SQLite pour les tests) | Fourni par Hostinger |
| Front | Blade + Livewire 4 + Alpine.js + Tailwind CSS 4 | Pas de framework JS lourd. Livewire 4 = successeur direct de Livewire 3 (même API), seule version compatible Laravel 13 |
| Animations | CSS 3D + GSAP (ScrollTrigger) | Légères, chargées à la demande |
| PDF | barryvdh/laravel-dompdf | 100 % PHP, pas de binaire |
| Files d'attente | driver `database` + cron | Pas de démon sur mutualisé : `queue:work --stop-when-empty` lancé chaque minute par le scheduler |
| Vidéos | `VideoStorage` (pilotes `local` / `bunny`) | Bascule via `VIDEO_DRIVER` dans `.env`, sans toucher au code |

## 2. Règle n°1 — comment elle est garantie dans le code

1. **Middleware `company.approved`** (`EnsureCompanyIsApproved`) sur toutes les routes talents, vidéos, favoris, squads « réels », messagerie entreprise→talent, et sur la route qui sert les fichiers vidéo.
2. **Composants Livewire** : chaque composant qui touche aux talents appelle `abort_unless(auth()->user()?->canViewTalents(), 403)` dans `mount()` **et** dans chaque action (trait `GuardsTalentAccess`).
3. **`TalentPublicResource`** : seule porte de sortie des données talents vers une entreprise. Liste blanche de champs. Aucun nom de famille, e-mail, téléphone, lien, pseudo, site, adresse. Les vues entreprise ne reçoivent que des tableaux issus de cette ressource.
4. **`TalentTeaserResource`** : version encore plus réduite pour visiteurs / entreprises en attente (cartes floutées) — catégorie, niches, région, palier, note, prix « à partir de », miniature floutée côté serveur.
5. **`ContactFilter`** : détecte et masque e-mails, téléphones, @pseudos, liens (instagram, tiktok, wa.me, t.me, snapchat…) dans bios, packs, messages, candidatures ; crée une `ContactAlert` pour l'admin.
6. **Vidéos** : fichiers dans `storage/app/private/videos` (jamais `public`), URLs signées de 5 min liées à l'utilisateur, `controlsList="nodownload"`, filigrane (FFmpeg si dispo, sinon calque CSS), extraits vitrine = fichiers séparés générés à l'avance, miniatures floutées générées côté serveur (GD).
7. **SEO** : pages talents en `noindex`, exclues du sitemap ; URLs par UUID.
8. **Tests** (`tests/Feature/RuleOneTest.php`) : visiteur et entreprise non validée → redirection/403 sur toutes les routes talents/vidéos ; la réponse à une entreprise validée ne contient ni nom de famille, ni e-mail, ni téléphone, ni lien social.

## 3. Modèle de données

```
users ─┬─ 1:1 talent_profiles ─┬─ n:n categories (secondaires) / primary_category_id
       │                       ├─ n:n niches (= Univers, max 5)
       │                       ├─ n:n languages
       │                       ├─ 1:n social_accounts   (liens/pseudos : admin seulement)
       │                       ├─ 1:n packs (max 4)
       │                       ├─ 1:n unavailabilities (jours)
       │                       ├─ 1:n videos (showreel | portfolio | casting)
       │                       ├─ 1:n casting_applications
       │                       ├─ 1:n missions ── 1:1 reviews
       │                       └─ 1:n boosts
       │
       ├─ 1:1 companies ─┬─ n:n niches (intérêts)
       │                 ├─ 1:n favorite_lists ── n:n talent_profiles (favorite_list_items)
       │                 ├─ 1:n castings ── 1:n casting_applications
       │                 ├─ 1:n briefs (shortlist JSON + scores)
       │                 ├─ 1:n squads ── 1:n squad_members (rôle, talent, pack)
       │                 └─ 1:n talent_requests (CRM) ─┬─ n:n talent_profiles (request_proposals)
       │                                               └─ 1:n request_activities
       ├─ 1:n subscriptions ── plans
       ├─ 1:n orders (offre, plan, boost, casting sponsorisé) ── 1:1 invoices
       └─ n:n conversations (conversation_participants) ── 1:n messages

Référentiels : categories (arborescentes), niches (+ identité visuelle d'Univers), languages, cities,
settings (clé/valeur), pages (CGU, FAQ…), offers (clé en main), case_studies, testimonials, partner_logos.
Statistiques : analytics_events (entonnoir), video_views, profile_views. Modération : contact_alerts.
```

Statuts :
- **Talent** : `draft → pending → published` (ou `changes_requested`, `suspended`)
- **Entreprise** : `pending → approved` (ou `rejected`, `suspended`)
- **Vidéo** : `processing → pending → approved` (ou `rejected`)
- **Candidature** : `received → shortlisted → selected` / `rejected` (Kanban)
- **Demande (CRM)** : `new → in_progress → selection_sent → done` / `cancelled`
- **Mission** : `planned → in_progress → completed` / `cancelled` — seule une mission `completed` débloque l'avis.

## 4. Arborescence des pages

```
PUBLIC (visiteurs)
/                         Accueil (mur vivant, compteurs, vitrine Best of, cartes floutées, simulateur…)
/univers                  Sélecteur d'Univers (carrousel 3D)
/univers/{niche}          Page d'univers (identité visuelle propre)
/categories/{category}    Page catégorie SEO (compteurs, fourchettes de prix, cartes floutées)
/simulateur               Simulateur de recherche ouvert
/squad-builder            Démo Squad Builder (aperçu)
/offres                   Offres clé en main + abonnements
/pour-les-entreprises     Page de vente + « Laissez-nous trouver pour vous »
/pour-les-talents         Page talents + inscription
/castings                 Liste publique des castings (sans nom de marque)
/castings/{uuid}          Détail casting
/pages/{slug}             CGU, confidentialité, mentions légales, FAQ, à propos
/contact
/inscription/talent  /inscription/entreprise  /connexion  /mot-de-passe-oublie

TALENT (/talent/…)
onboarding (5 étapes) · tableau de bord · profil · vidéos (upload fractionné) · packs · disponibilités
castings recommandés · candidatures · messages · avis · statistiques · abonnement Pro / boost

ENTREPRISE (/entreprise/…)
onboarding · espace d'attente actif (si non validée) · fil « Pour vous » · explorer · profil talent anonymisé
favoris (listes) · squads · brief intelligent + shortlist · castings + Kanban · demandes · messages
missions & avis · abonnement · commandes & factures

ADMIN (/admin/…)
tableau de bord KPI · entreprises (validation) · talents (validation, non anonymisés) · vidéos (modération)
alertes de contournement · CRM demandes · missions · castings · avis · conversations
vitrine (Best of, à la une) · univers/catégories/niches/langues/villes · matching (pondérations)
études de cas / témoignages / logos · offres · plans · commandes/factures · utilisateurs · pages · paramètres · exports CSV
```

## 5. Services principaux

| Service | Rôle |
|---|---|
| `App\Services\ContactFilter` | Détection / masquage des coordonnées + alertes |
| `App\Services\Video\VideoStorage` | Abstraction stockage + URLs signées (pilotes Local / Bunny) |
| `App\Services\Video\VideoProcessor` | FFmpeg optionnel : métadonnées, filigrane, version légère, miniature, flou, extrait 5 s |
| `App\Services\MatchingService` | Score de compatibilité pondéré (PHP pur) |
| `App\Services\SquadBuilder` | Composition d'équipe par objectif |
| `App\Services\AiBriefAssistant` | Interface IA (désactivée par défaut) |
| `App\Services\FeedService` | Fil « Pour vous » personnalisé |
| `App\Services\ProfileScorer` | Complétion du profil, fiabilité, palier |
| `App\Services\Billing\*` | Quotas d'abonnement, commandes, factures PDF, Stripe (désactivé) |
| `App\Support\Settings` | Paramètres éditables en back-office |
