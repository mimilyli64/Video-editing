<?php

namespace Database\Seeders;

use App\Models\Category;
use App\Models\City;
use App\Models\Language;
use App\Models\Niche;
use Illuminate\Database\Seeder;

/**
 * Données de référence indispensables (aussi en production) :
 * catégories, niches/univers avec leur identité visuelle, langues, villes.
 */
class ReferenceSeeder extends Seeder
{
    public function run(): void
    {
        $categories = [
            ['live', 'radio', 'live', 'live', ['fr' => 'Animatrice live / assistante commerciale digitale', 'en' => 'Live host / digital sales assistant', 'ar' => 'منشطة بث مباشر / مساعدة مبيعات رقمية'],
                ['fr' => 'Live shopping TikTok Shop, Instagram, Facebook, Whatnot', 'en' => 'Live shopping on TikTok Shop, Instagram, Facebook, Whatnot', 'ar' => 'التسوق المباشر على تيك توك وإنستغرام وفيسبوك']],
            ['videaste', 'camera', 'videaste', 'videaste', ['fr' => 'Caméraman / vidéaste', 'en' => 'Camera operator / videographer', 'ar' => 'مصور فيديو'],
                ['fr' => 'Tournage pub, corporate, événementiel, immobilier, clip', 'en' => 'Ads, corporate, events, real estate, music videos', 'ar' => 'تصوير إعلانات وفعاليات وعقارات']],
            ['monteur', 'scissors', 'monteur', 'monteur', ['fr' => 'Monteur vidéo / motion designer', 'en' => 'Video editor / motion designer', 'ar' => 'مونتير / مصمم موشن'],
                ['fr' => 'Montage vertical, YouTube, pub, motion design', 'en' => 'Vertical, YouTube and ad editing, motion design', 'ar' => 'مونتاج عمودي ويوتيوب وإعلانات']],
            ['ugc', 'sparkles', 'ugc', 'ugc', ['fr' => 'Créateur de contenu UGC', 'en' => 'UGC content creator', 'ar' => 'صانع محتوى UGC'],
                ['fr' => 'Unboxing, témoignage, tutoriel, hooks publicitaires', 'en' => 'Unboxing, testimonials, tutorials, ad hooks', 'ar' => 'فتح العلب، شهادات، دروس']],
            ['influenceur', 'megaphone', 'influenceur', 'influenceur', ['fr' => 'Influenceur', 'en' => 'Influencer', 'ar' => 'مؤثر'],
                ['fr' => 'Audience engagée sur Instagram, TikTok, YouTube, Snapchat', 'en' => 'Engaged audiences on Instagram, TikTok, YouTube, Snapchat', 'ar' => 'جمهور متفاعل على الشبكات']],
            ['scenariste', 'pen', 'scenariste', 'scenariste', ['fr' => 'Scénariste', 'en' => 'Scriptwriter', 'ar' => 'كاتب سيناريو'],
                ['fr' => 'Spots pub, scripts UGC, hooks TikTok, courts-métrages', 'en' => 'Ad spots, UGC scripts, TikTok hooks, short films', 'ar' => 'إعلانات، سكريبتات، أفلام قصيرة']],
            ['polyvalent', 'film', 'ugc', 'polyvalent', ['fr' => 'Créateur vidéo polyvalent', 'en' => 'All-round video creator', 'ar' => 'صانع فيديو متعدد المهارات'],
                ['fr' => 'Pour celles et ceux qui font tout, du tournage au montage', 'en' => 'For those who do it all, from shooting to editing', 'ar' => 'من التصوير إلى المونتاج']],
        ];

        foreach ($categories as $i => [$slug, $icon, $group, $role, $name, $desc]) {
            Category::updateOrCreate(['slug' => $slug], [
                'name' => $name, 'description' => $desc, 'icon' => $icon, 'attribute_group' => $group,
                'squad_role' => $role, 'sort' => $i, 'is_active' => true,
            ]);
        }

        $scen = Category::where('slug', 'scenariste')->first();
        Category::updateOrCreate(['slug' => 'scenariste-pub'], ['parent_id' => $scen->id, 'name' => ['fr' => 'Scénariste publicité', 'en' => 'Ad scriptwriter', 'ar' => 'كاتب إعلانات'], 'icon' => 'pen', 'attribute_group' => 'scenariste', 'squad_role' => 'scenariste', 'sort' => 1]);
        Category::updateOrCreate(['slug' => 'scenariste-film'], ['parent_id' => $scen->id, 'name' => ['fr' => 'Scénariste film / court-métrage / série', 'en' => 'Film / short / series writer', 'ar' => 'كاتب أفلام ومسلسلات'], 'icon' => 'film', 'attribute_group' => 'scenariste', 'squad_role' => 'scenariste', 'sort' => 2]);

        // Niches = Univers : [slug, icône, couleurs, nom FR/EN/AR, accroche FR, formats qui marchent]
        $niches = [
            ['beaute', 'sparkles', ['#F9A8D4', '#EC4899', '#FBCFE8'], ['Beauté & cosmétique', 'Beauty & cosmetics', 'الجمال ومستحضرات التجميل'], 'Rose nacré, lumière douce : les créateurs qui font briller vos produits.', ['avant_apres', 'tutoriel', 'temoignage']],
            ['mode', 'tag', ['#A78BFA', '#F472B6', '#FDE68A'], ['Mode', 'Fashion', 'الموضة'], 'Lookbooks, try-on hauls et défilés en vertical.', ['unboxing', 'face_camera', 'hook']],
            ['luxe', 'crown', ['#D4AF37', '#1F1F1F', '#F5E6B8'], ['Luxe', 'Luxury', 'الفخامة'], 'Élégance, rareté et images léchées.', ['pub', 'voix_off']],
            ['food', 'gift', ['#F97316', '#EF4444', '#FACC15'], ['Food & restauration', 'Food & restaurants', 'الطعام والمطاعم'], 'Ça grésille, ça fond, ça donne faim.', ['tutoriel', 'temoignage', 'pub']],
            ['tech', 'zap', ['#22D3EE', '#6366F1', '#A3E635'], ['Tech & high-tech', 'Tech', 'التكنولوجيا'], 'Unboxings nets, démos claires, specs qui parlent.', ['unboxing', 'tutoriel', 'voix_off']],
            ['gaming', 'target', ['#8B5CF6', '#22C55E', '#06B6D4'], ['Gaming', 'Gaming', 'الألعاب'], 'Streams, réactions et culture gamer.', ['face_camera', 'hook']],
            ['sport', 'trending', ['#22C55E', '#14B8A6', '#FACC15'], ['Sport & fitness', 'Sport & fitness', 'الرياضة واللياقة'], 'Énergie, sueur et résultats visibles.', ['avant_apres', 'tutoriel']],
            ['sante', 'heart', ['#34D399', '#60A5FA', '#E0F2FE'], ['Santé & bien-être', 'Health & wellness', 'الصحة والعافية'], 'Douceur, confiance et pédagogie.', ['temoignage', 'tutoriel']],
            ['parentalite', 'users', ['#FDBA74', '#F9A8D4', '#BFDBFE'], ['Parentalité & enfants', 'Parenting & kids', 'الأبوة والأطفال'], 'Le quotidien des familles, avec sincérité.', ['temoignage', 'face_camera']],
            ['education', 'layers', ['#3B82F6', '#8B5CF6', '#F472B6'], ['Éducation & formation', 'Education & training', 'التعليم والتدريب'], 'Apprendre en 60 secondes chrono.', ['tutoriel', 'voix_off']],
            ['etudes', 'compass', ['#1E3A8A', '#22D3EE', '#A855F7'], ['Études & étudiants', 'Studies & students', 'الدراسة والطلاب'], 'Bleu nuit et néon : études à l’étranger, écoles, langues.', ['temoignage', 'face_camera', 'hook']],
            ['commercial', 'cart', ['#F97316', '#FB923C', '#FDE047'], ['Commercial & vente', 'Sales & commerce', 'التجارة والمبيعات'], 'Orange énergique : live shopping, démo produit, vente en ligne.', ['live', 'hook', 'unboxing']],
            ['voyage', 'globe', ['#0EA5E9', '#0369A1', '#FBBF24'], ['Voyage & tourisme', 'Travel & tourism', 'السفر والسياحة'], 'Bleu océan et lumière dorée.', ['voix_off', 'face_camera']],
            ['automobile', 'rocket', ['#EF4444', '#111827', '#9CA3AF'], ['Automobile', 'Automotive', 'السيارات'], 'Vitesse, chrome et sensations.', ['pub', 'voix_off']],
            ['immobilier', 'building', ['#64748B', '#0EA5E9', '#E2E8F0'], ['Immobilier', 'Real estate', 'العقارات'], 'Visites immersives et plans drone.', ['pub', 'voix_off']],
            ['finance', 'wallet', ['#10B981', '#0F766E', '#FDE68A'], ['Finance & business', 'Finance & business', 'المال والأعمال'], 'Crédibilité et pédagogie.', ['face_camera', 'voix_off']],
            ['b2b', 'briefcase', ['#6366F1', '#0EA5E9', '#C7D2FE'], ['B2B / SaaS', 'B2B / SaaS', 'B2B / برمجيات'], 'Démos produit et témoignages clients.', ['tutoriel', 'temoignage']],
            ['maison', 'home', ['#D97706', '#A16207', '#FEF3C7'], ['Maison & déco', 'Home & decor', 'المنزل والديكور'], 'Avant/après et ambiances cosy.', ['avant_apres', 'tutoriel']],
            ['animaux', 'heart', ['#FB923C', '#A3E635', '#FDE68A'], ['Animaux', 'Pets', 'الحيوانات'], 'Craquants, drôles et irrésistibles.', ['face_camera', 'hook']],
            ['mariage', 'gift', ['#F5D0FE', '#E879F9', '#FEF9C3'], ['Mariage & événementiel', 'Weddings & events', 'الأعراس والفعاليات'], 'Émotion et souvenirs.', ['clip', 'evenementiel']],
            ['musique', 'volume', ['#EC4899', '#8B5CF6', '#22D3EE'], ['Musique & divertissement', 'Music & entertainment', 'الموسيقى والترفيه'], 'Clips, live et show.', ['clip', 'face_camera']],
            ['humour', 'sparkles', ['#FACC15', '#F97316', '#F472B6'], ['Humour', 'Comedy', 'الكوميديا'], 'Sketchs qui font vendre en riant.', ['hook', 'face_camera']],
            ['lifestyle', 'sun', ['#F472B6', '#FB923C', '#A78BFA'], ['Lifestyle', 'Lifestyle', 'أسلوب الحياة'], 'Le quotidien inspirant.', ['face_camera', 'voix_off']],
            ['ecommerce', 'cart', ['#F43F5E', '#F97316', '#22D3EE'], ['E-commerce / Alibaba-TikTok Shop', 'E-commerce / TikTok Shop', 'التجارة الإلكترونية'], 'Produits qui partent en rupture.', ['unboxing', 'hook', 'live']],
        ];

        foreach ($niches as $i => [$slug, $icon, $colors, $names, $tagline, $formats]) {
            Niche::updateOrCreate(['slug' => $slug], [
                'name' => ['fr' => $names[0], 'en' => $names[1], 'ar' => $names[2]],
                'tagline' => ['fr' => $tagline, 'en' => $tagline, 'ar' => $tagline],
                'icon' => $icon,
                'color_primary' => $colors[0], 'color_secondary' => $colors[1], 'color_accent' => $colors[2],
                'best_formats' => $formats,
                'video_path' => file_exists(public_path("videos/univers/$slug.mp4")) ? "videos/univers/$slug.mp4" : null,
                'poster_path' => file_exists(public_path("images/univers/$slug.jpg")) ? "images/univers/$slug.jpg" : null,
                'is_universe' => true, 'is_visible' => true, 'sort' => $i,
            ]);
        }

        $languages = [
            ['fr', 'Français', 'French', 'الفرنسية'], ['ar', 'Arabe', 'Arabic', 'العربية'], ['darija', 'Darija', 'Darija', 'الدارجة'],
            ['en', 'Anglais', 'English', 'الإنجليزية'], ['kab', 'Kabyle', 'Kabyle', 'القبائلية'], ['de', 'Allemand', 'German', 'الألمانية'],
            ['es', 'Espagnol', 'Spanish', 'الإسبانية'], ['it', 'Italien', 'Italian', 'الإيطالية'], ['tr', 'Turc', 'Turkish', 'التركية'], ['pt', 'Portugais', 'Portuguese', 'البرتغالية'],
        ];
        foreach ($languages as $i => [$code, $fr, $en, $ar]) {
            Language::updateOrCreate(['code' => $code], ['name' => compact('fr', 'en', 'ar'), 'sort' => $i]);
        }

        $cities = [
            ['Paris', 'Île-de-France', 'FR'], ['Lyon', 'Auvergne-Rhône-Alpes', 'FR'], ['Marseille', 'Provence-Alpes-Côte d’Azur', 'FR'],
            ['Lille', 'Hauts-de-France', 'FR'], ['Bordeaux', 'Nouvelle-Aquitaine', 'FR'], ['Toulouse', 'Occitanie', 'FR'], ['Nice', 'Provence-Alpes-Côte d’Azur', 'FR'],
            ['Nantes', 'Pays de la Loire', 'FR'], ['Strasbourg', 'Grand Est', 'FR'], ['Montpellier', 'Occitanie', 'FR'],
            ['Bruxelles', 'Bruxelles-Capitale', 'BE'], ['Genève', 'Genève', 'CH'], ['Montréal', 'Québec', 'CA'],
            ['Alger', 'Alger', 'DZ'], ['Oran', 'Oran', 'DZ'], ['Constantine', 'Constantine', 'DZ'], ['Tizi Ouzou', 'Kabylie', 'DZ'], ['Béjaïa', 'Kabylie', 'DZ'],
            ['Casablanca', 'Casablanca-Settat', 'MA'], ['Rabat', 'Rabat-Salé-Kénitra', 'MA'], ['Marrakech', 'Marrakech-Safi', 'MA'], ['Tunis', 'Tunis', 'TN'], ['Dubaï', 'Dubaï', 'AE'],
        ];
        foreach ($cities as [$name, $region, $country]) {
            City::updateOrCreate(['name' => $name, 'country' => $country], ['region' => $region]);
        }
    }
}
