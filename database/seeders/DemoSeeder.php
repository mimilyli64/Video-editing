<?php

namespace Database\Seeders;

use App\Models\Casting;
use App\Models\Category;
use App\Models\City;
use App\Models\Company;
use App\Models\Language;
use App\Models\Mission;
use App\Models\Niche;
use App\Models\Review;
use App\Models\TalentProfile;
use App\Models\User;
use App\Services\ProfileScorer;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;

/**
 * Données fictives de démonstration : 30 talents, 5 entreprises, 6 castings, missions et avis, un admin.
 * Mot de passe de tous les comptes de démo : « password ».
 */
class DemoSeeder extends Seeder
{
    public function run(): void
    {
        $pwd = Hash::make('password');
        $cat = Category::pluck('id', 'slug');
        $niche = Niche::pluck('id', 'slug');
        $lang = Language::pluck('id', 'code');
        $cities = City::all()->keyBy('name');

        User::firstOrCreate(['email' => 'admin@talentx.test'], ['name' => 'Agence', 'password' => $pwd, 'role' => 'admin', 'status' => 'active'])
            ->forceFill(['email_verified_at' => now()])->save();

        // [prénom, catégorie, niches, ville, langues, années, abonnés, bio, packs [titre, prix, jours]]
        $talents = [
            ['Inès', 'ugc', ['beaute', 'mode'], 'Paris', ['fr', 'en'], 4, 18000, 'Créatrice UGC spécialisée beauté et soins. Hooks courts, avant/après, routines face caméra.', [['1 vidéo UGC 30 s', 180, 5], ['Pack 3 vidéos + 3 hooks', 450, 7]]],
            ['Yanis', 'ugc', ['tech', 'gaming'], 'Lyon', ['fr'], 3, 9000, 'Unboxings et tests produits high-tech, ton direct et énergique.', [['1 unboxing 45 s', 150, 4], ['Pack 3 vidéos tech', 390, 8]]],
            ['Sofia', 'ugc', ['food', 'lifestyle'], 'Marseille', ['fr', 'es'], 2, 6500, 'Recettes rapides et dégustations : je donne envie de goûter en 20 secondes.', [['1 vidéo recette', 140, 4], ['Pack 4 vidéos food', 480, 10]]],
            ['Amel', 'ugc', ['beaute', 'sante'], 'Alger', ['fr', 'ar', 'darija'], 3, 22000, 'UGC beauté et bien-être pour le marché algérien et la diaspora.', [['1 vidéo témoignage', 12000, 5], ['Pack 3 vidéos', 30000, 8]]],
            ['Léa', 'ugc', ['parentalite', 'maison'], 'Nantes', ['fr'], 5, 31000, 'Maman de deux enfants, je filme des vidéos sincères pour les marques famille et maison.', [['1 vidéo UGC', 200, 6], ['Pack 5 vidéos', 850, 12]]],
            ['Karim', 'ugc', ['sport', 'sante'], 'Toulouse', ['fr', 'ar'], 2, 12000, 'Coach sportif, vidéos UGC nutrition et équipement, beaucoup d’énergie.', [['1 vidéo UGC', 160, 5]]],
            ['Nora', 'ugc', ['ecommerce', 'mode'], 'Casablanca', ['fr', 'ar', 'darija'], 3, 15000, 'Try-on, hauls et vidéos produits pour boutiques en ligne.', [['1 vidéo try-on', 1500, 4], ['Pack 3 vidéos', 3900, 7]]],
            ['Camille', 'live', ['beaute', 'ecommerce'], 'Paris', ['fr', 'en'], 6, 45000, 'Animatrice de live shopping : 120 lives animés, taux de conversion suivi.', [['Live 1 h', 350, 3], ['Pack 4 lives', 1200, 14]]],
            ['Lina', 'live', ['mode', 'luxe'], 'Bruxelles', ['fr', 'en'], 4, 28000, 'Lives mode et accessoires, à l’aise avec les questions du public.', [['Live 1 h 30', 420, 3]]],
            ['Meriem', 'live', ['commercial', 'ecommerce'], 'Oran', ['fr', 'ar', 'darija'], 3, 19000, 'Assistante commerciale digitale : lives TikTok, gestion des commentaires et ventes.', [['Live 2 h', 15000, 2], ['Pack mensuel 8 lives', 100000, 30]]],
            ['Thomas', 'videaste', ['automobile', 'sport'], 'Lyon', ['fr', 'en'], 8, 0, 'Vidéaste et cadreur, tournages produits et événements, matériel cinéma.', [['Demi-journée de tournage', 450, 7], ['Journée + montage', 1100, 10]]],
            ['Rayan', 'videaste', ['immobilier', 'voyage'], 'Bordeaux', ['fr'], 5, 0, 'Visites immobilières et vidéos de destinations, drone certifié.', [['Visite immobilière', 380, 5]]],
            ['Sarah', 'videaste', ['mariage', 'lifestyle'], 'Nice', ['fr', 'it'], 6, 0, 'Films de mariage et contenus lifestyle à la lumière naturelle.', [['Tournage 4 h', 600, 14]]],
            ['Adam', 'videaste', ['b2b', 'education'], 'Montréal', ['fr', 'en'], 7, 0, 'Vidéos corporate, interviews et formations en ligne.', [['Interview filmée', 700, 10]]],
            ['Hugo', 'monteur', ['gaming', 'humour'], 'Lille', ['fr'], 4, 0, 'Monteur rythmé pour TikTok et YouTube, sous-titres animés et sound design.', [['Montage 3 vidéos courtes', 210, 4], ['Montage YouTube 10 min', 320, 6]]],
            ['Jade', 'monteur', ['beaute', 'mode'], 'Paris', ['fr', 'en'], 5, 0, 'Motion designer : habillages, transitions et templates de marque.', [['Pack 5 montages', 400, 7]]],
            ['Bilal', 'monteur', ['ecommerce', 'commercial'], 'Tunis', ['fr', 'ar'], 3, 0, 'Montage de publicités performance, plusieurs versions de hooks pour vos tests.', [['5 variantes de pub', 350, 5]]],
            ['Élodie', 'monteur', ['education', 'finance'], 'Strasbourg', ['fr', 'de'], 6, 0, 'Montage pédagogique, schémas animés et vidéos explicatives.', [['Vidéo explicative 2 min', 450, 8]]],
            ['Mehdi', 'influenceur', ['gaming', 'tech'], 'Marseille', ['fr', 'ar'], 5, 240000, 'Créateur gaming et tech, communauté très engagée de 18-30 ans.', [['Story x3', 600, 3], ['Vidéo dédiée', 1800, 10]]],
            ['Chloé', 'influenceur', ['voyage', 'lifestyle'], 'Genève', ['fr', 'en'], 6, 86000, 'Voyage et art de vivre, audience CSP+ en Suisse et en France.', [['Post + 3 stories', 1200, 7]]],
            ['Assia', 'influenceur', ['mode', 'beaute'], 'Alger', ['fr', 'ar', 'darija', 'kab'], 4, 150000, 'Mode modeste et beauté, audience Algérie et diaspora.', [['Reel dédié', 90000, 7]]],
            ['Lucas', 'influenceur', ['sport', 'food'], 'Montpellier', ['fr'], 3, 42000, 'Fitness et nutrition, programmes et recettes healthy.', [['Reel + stories', 700, 5]]],
            ['Salma', 'influenceur', ['parentalite', 'education'], 'Rabat', ['fr', 'ar'], 5, 64000, 'Maman et enseignante, conseils éducation et parentalité.', [['Reel dédié', 6000, 7]]],
            ['Manon', 'scenariste-pub', ['beaute', 'commercial'], 'Paris', ['fr', 'en'], 7, 0, 'Scénarios publicitaires et hooks : 300 scripts UGC écrits, testés en A/B.', [['10 hooks', 150, 3], ['Script complet pub 30 s', 250, 4]]],
            ['Nassim', 'scenariste-film', ['humour', 'musique'], 'Lyon', ['fr'], 6, 0, 'Scénariste de courts-métrages et séries web, univers humour.', [['Scénario court 3 min', 500, 10]]],
            ['Julie', 'scenariste-pub', ['tech', 'b2b'], 'Nantes', ['fr', 'en'], 5, 0, 'Scripts B2B et SaaS : démos produits claires et vivantes.', [['Script démo produit', 300, 5]]],
            ['Anis', 'polyvalent', ['food', 'ecommerce'], 'Constantine', ['fr', 'ar'], 4, 11000, 'Je tourne, je monte et je joue : vidéo complète de A à Z.', [['Vidéo clé en main', 25000, 7]]],
            ['Clara', 'polyvalent', ['mode', 'luxe'], 'Paris', ['fr', 'en', 'it'], 6, 27000, 'Créatrice vidéo complète pour marques de mode : idée, tournage, montage.', [['Vidéo complète', 650, 8], ['Pack 3 vidéos', 1700, 15]]],
            ['Malik', 'polyvalent', ['sport', 'automobile'], 'Casablanca', ['fr', 'ar', 'en'], 5, 33000, 'Tournages dynamiques, drone et montage nerveux.', [['Vidéo complète', 5000, 7]]],
            ['Yasmine', 'polyvalent', ['voyage', 'food'], 'Dubaï', ['fr', 'ar', 'en'], 4, 52000, 'Contenus hôtels, restaurants et expériences au Moyen-Orient.', [['Reportage hôtel', 900, 7]]],
        ];

        $profiles = [];
        foreach ($talents as $i => [$first, $catSlug, $niches, $city, $langs, $years, $followers, $bio, $packs]) {
            $email = 'talent'.($i + 1).'@talentx.test';
            $user = User::firstOrCreate(['email' => $email], ['name' => $first, 'last_name' => 'Démo', 'password' => $pwd, 'role' => 'talent', 'status' => 'active']);
            $user->forceFill(['email_verified_at' => now()])->save();
            $c = $cities[$city];
            $dz = in_array($city, ['Alger', 'Oran', 'Constantine', 'Tizi Ouzou', 'Béjaïa']);
            $ma = in_array($city, ['Casablanca', 'Rabat', 'Marrakech']);
            $currency = $dz ? 'DZD' : 'EUR';
            $p = TalentProfile::firstOrNew(['user_id' => $user->id]);
            $p->fill([
                'primary_category_id' => $cat[$catSlug], 'bio' => $bio, 'city_id' => $c->id, 'region' => $c->region,
                'country' => $dz ? 'DZ' : ($ma ? 'MA' : (['Tunis' => 'TN', 'Dubaï' => 'AE', 'Montréal' => 'CA', 'Bruxelles' => 'BE', 'Genève' => 'CH'][$city] ?? 'FR')),
                'can_travel' => $i % 3 === 0, 'remote' => true, 'years_experience' => $years,
                'total_followers' => $followers, 'follower_tier' => $followers ? TalentProfile::tierFor($followers) : null,
                'engagement_rate' => $followers ? round(2 + ($i % 5) * 0.8, 2) : null,
                'min_price' => collect($packs)->min(1), 'currency' => $currency,
                'availability' => $i % 7 === 3 ? 'busy' : 'available', 'show_first_name' => $i % 4 === 0,
                'onboarding_step' => 5, 'response_rate' => 80 + ($i * 7) % 20, 'published_at' => now()->subDays($i * 2),
                'details' => ['formats' => ['unboxing', 'testimonial', 'tutorial'][$i % 3] === 'unboxing' ? ['unboxing', 'hook'] : ['testimonial', 'tutorial']],
            ]);
            $p->user_id = $user->id;
            $p->forceFill(['status' => 'published', 'is_verified' => $i % 3 !== 2, 'verified_at' => now(), 'is_featured' => $i < 6]);
            $p->save();
            $p->niches()->sync(array_map(fn ($n) => $niche[$n], $niches));
            $p->languages()->sync(array_map(fn ($l) => $lang[$l], $langs));
            $p->packs()->delete();
            foreach ($packs as $k => [$t, $price, $days]) {
                $p->packs()->create(['title' => $t, 'description' => __('Livraison en :d jours, 1 retouche incluse.', ['d' => $days]), 'price' => $price, 'currency' => $currency, 'delivery_days' => $days, 'revisions' => 1, 'sort' => $k]);
            }
            $profiles[] = $p;
        }

        $companies = [];
        foreach ([['Glow Lab', 'Cosmétique', 'approved'], ['Urban Kicks', 'Mode & sneakers', 'approved'], ['Saveurs d’Ici', 'Agroalimentaire', 'approved'], ['NovaTech', 'High-tech', 'approved'], ['Atlas Voyages', 'Tourisme', 'pending']] as $k => [$name, $sector, $status]) {
            $u = User::firstOrCreate(['email' => 'marque'.($k + 1).'@talentx.test'], ['name' => ['Lina', 'Marc', 'Sophie', 'Ryad', 'Nadia'][$k], 'password' => $pwd, 'role' => 'entreprise', 'status' => 'active', 'phone' => '0600000000']);
            $u->forceFill(['email_verified_at' => now()])->save();
            $co = Company::firstOrNew(['user_id' => $u->id]);
            $co->fill(['name' => $name, 'sector' => $sector, 'phone' => '0600000000', 'main_need' => 'Vidéos courtes pour nos réseaux sociaux.', 'onboarded' => true, 'creator_types' => ['ugc', 'live']]);
            $co->user_id = $u->id;
            $co->forceFill(['status' => $status, 'approved_at' => $status === 'approved' ? now() : null])->save();
            $companies[] = $co;
        }

        $castings = [
            [0, '5 vidéos UGC pour notre sérum éclat', 'ugc', 'beaute', 300, 600, 'Vidéos verticales 30 s pour TikTok et Instagram : routine du matin, avant/après, hook fort.'],
            [1, 'Live shopping lancement collection été', 'live', 'mode', 400, 800, 'Animation d’un live de 1 h 30 sur TikTok Shop, présentation de 20 pièces.'],
            [2, 'Recettes rapides avec nos sauces', 'ugc', 'food', 200, 450, '3 vidéos recettes de moins de 45 secondes, ton chaleureux et gourmand.'],
            [3, 'Unboxing de nos écouteurs sans fil', 'ugc', 'tech', 150, 350, 'Déballage, premières impressions et test du son en situation réelle.'],
            [null, 'Monteur pour série de vidéos éducatives', 'monteur', 'education', 500, 1200, 'Montage de 10 vidéos de 3 minutes avec schémas animés.'],
            [0, 'Influenceuse beauté pour campagne Ramadan', 'influenceur', 'beaute', 1000, 3000, 'Reel dédié et stories, audience Maghreb et diaspora.'],
        ];
        foreach ($castings as $k => [$co, $title, $c, $n, $min, $max, $desc]) {
            $casting = Casting::firstOrNew(['title' => $title]);
            $casting->fill(['description' => $desc, 'category_id' => $cat[$c], 'niche_id' => $niche[$n], 'budget_min' => $min, 'budget_max' => $max, 'currency' => 'EUR', 'deadline' => now()->addDays(5 + $k * 3), 'status' => 'open', 'is_sponsored' => $k === 1]);
            $casting->company_id = $co === null ? null : $companies[$co]->id;
            $casting->save();
            foreach (collect($profiles)->filter(fn ($p) => $p->primary_category_id === $cat[$c])->take(3)->values() as $j => $p) {
                $casting->applications()->firstOrCreate(['talent_profile_id' => $p->id], ['message' => 'Bonjour, ce projet me correspond parfaitement : j’ai déjà réalisé plusieurs vidéos dans cet univers.', 'status' => ['received', 'shortlisted', 'received'][$j], 'position' => $j]);
            }
        }

        $comments = ['Vidéos livrées en avance, très naturelles. Nos ventes ont suivi !', 'Super professionnel(le), à l’écoute du brief.', 'Excellent rapport qualité-prix, nous recommandons.', 'Créativité au rendez-vous, hooks très efficaces.', 'Communication fluide via l’agence, résultat top.'];
        foreach (array_slice($profiles, 0, 18) as $i => $p) {
            $co = $companies[$i % 4];
            $pack = $p->packs()->first();
            $m = Mission::firstOrCreate(['company_id' => $co->id, 'talent_profile_id' => $p->id, 'title' => 'Mission démo : '.$pack->title], [
                'client_amount' => $pack->price * 1.25, 'talent_amount' => $pack->price, 'currency' => $pack->currency, 'status' => 'completed',
                'starts_on' => now()->subDays(30 + $i), 'completed_at' => now()->subDays(10 + $i), 'category_id' => $p->primary_category_id,
            ]);
            Review::firstOrCreate(['mission_id' => $m->id], ['company_id' => $co->id, 'talent_profile_id' => $p->id, 'rating' => [5, 5, 4, 5, 4][$i % 5], 'comment' => $comments[$i % 5], 'status' => 'published']);
            $reviews = Review::where('talent_profile_id', $p->id)->where('status', 'published');
            $p->forceFill(['rating_avg' => round($reviews->avg('rating'), 2), 'rating_count' => $reviews->count(), 'missions_completed' => Mission::where('talent_profile_id', $p->id)->where('status', 'completed')->count()])->save();
        }

        foreach ($profiles as $p) {
            app(ProfileScorer::class)->refresh($p->fresh());
        }
    }
}
