<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Profils talents. Les champs marqués PRIVÉ ne sont jamais envoyés aux entreprises
 * (voir App\Http\Resources\TalentPublicResource).
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('talent_profiles', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->unique()->constrained()->cascadeOnDelete();
            $table->uuid('uuid')->unique();                 // identifiant d'URL non devinable
            $table->string('public_code', 10)->unique();    // ex. A127
            $table->boolean('show_first_name')->default(false); // l'admin autorise l'affichage du prénom
            $table->foreignId('primary_category_id')->nullable()->constrained('categories')->nullOnDelete();
            $table->text('bio')->nullable();                // filtrée anti-coordonnées
            $table->foreignId('city_id')->nullable()->constrained()->nullOnDelete();
            $table->string('region')->nullable();
            $table->string('country', 2)->default('FR');
            $table->string('address')->nullable();          // PRIVÉ
            $table->string('website')->nullable();          // PRIVÉ
            $table->boolean('can_travel')->default(false);
            $table->boolean('remote')->default(true);
            $table->unsignedTinyInteger('years_experience')->default(0);
            $table->string('apparent_age', 20)->nullable();
            $table->json('details')->nullable();            // attributs spécifiques à la catégorie
            // Influenceurs
            $table->unsignedBigInteger('total_followers')->default(0);
            $table->string('follower_tier', 10)->nullable()->index(); // nano | micro | macro | mega
            $table->decimal('engagement_rate', 5, 2)->nullable();
            $table->json('audience')->nullable();           // {countries:{}, ages:{}, genders:{}}
            // Tarifs / dispo
            $table->decimal('min_price', 10, 2)->nullable()->index();
            $table->string('currency', 3)->default('EUR');
            $table->string('availability', 20)->default('available')->index(); // available | busy | from
            $table->date('available_from')->nullable();
            // Workflow
            $table->string('status', 20)->default('draft')->index(); // draft | pending | changes_requested | published | suspended
            $table->text('admin_message')->nullable();
            $table->unsignedTinyInteger('onboarding_step')->default(1);
            // Confiance
            $table->boolean('is_verified')->default(false)->index();
            $table->timestamp('verified_at')->nullable();
            $table->boolean('is_featured')->default(false)->index();
            $table->unsignedInteger('featured_order')->default(0);
            $table->boolean('showcase_consent')->default(false); // accord pour la vitrine
            $table->timestamp('pro_until')->nullable();
            $table->timestamp('boost_until')->nullable()->index();
            $table->unsignedTinyInteger('completion')->default(0)->index();
            $table->unsignedTinyInteger('reliability')->default(0);
            $table->unsignedTinyInteger('response_rate')->default(100);
            $table->unsignedInteger('avg_response_minutes')->nullable();
            $table->unsignedInteger('missions_completed')->default(0);
            $table->decimal('rating_avg', 3, 2)->default(0)->index();
            $table->unsignedInteger('rating_count')->default(0);
            $table->unsignedInteger('views_count')->default(0);
            $table->unsignedInteger('favorites_count')->default(0);
            $table->unsignedInteger('search_appearances')->default(0);
            $table->timestamp('published_at')->nullable();
            $table->timestamps();
        });

        Schema::create('category_talent_profile', function (Blueprint $table) {
            $table->foreignId('category_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->primary(['category_id', 'talent_profile_id']);
        });

        Schema::create('niche_talent_profile', function (Blueprint $table) {
            $table->foreignId('niche_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->primary(['niche_id', 'talent_profile_id']);
        });

        Schema::create('language_talent_profile', function (Blueprint $table) {
            $table->foreignId('language_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->primary(['language_id', 'talent_profile_id']);
        });

        // Comptes réseaux : liens et pseudos visibles UNIQUEMENT par l'admin.
        Schema::create('social_accounts', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->string('network', 20); // instagram | tiktok | youtube | snapchat | linkedin | facebook
            $table->string('handle')->nullable(); // PRIVÉ
            $table->string('url')->nullable();    // PRIVÉ
            $table->unsignedBigInteger('followers')->default(0);
            $table->boolean('verified')->default(false);
            $table->timestamps();
        });

        Schema::create('packs', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->string('title');
            $table->text('description')->nullable();
            $table->decimal('price', 10, 2);
            $table->string('currency', 3)->default('EUR');
            $table->unsignedSmallInteger('delivery_days')->default(7);
            $table->unsignedTinyInteger('revisions')->default(1);
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('unavailabilities', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->date('date');
            $table->unique(['talent_profile_id', 'date']);
        });

        Schema::create('videos', function (Blueprint $table) {
            $table->id();
            $table->uuid('uuid')->unique();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->string('kind', 20)->default('portfolio')->index(); // showreel | portfolio | casting
            $table->string('title')->nullable();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->string('format', 30)->nullable(); // unboxing, temoignage, tutoriel...
            $table->string('disk', 20)->default('local');
            $table->string('path')->nullable();             // fichier complet (privé)
            $table->string('light_path')->nullable();       // version compressée (défilement)
            $table->string('thumbnail_path')->nullable();   // miniature nette (privée)
            $table->string('blurred_path')->nullable();     // miniature floutée côté serveur (publique)
            $table->string('teaser_path')->nullable();      // extrait 5 s filigrané (vitrine)
            $table->string('external_id')->nullable();      // id Bunny Stream
            $table->unsignedInteger('duration')->nullable();
            $table->unsignedBigInteger('size')->nullable();
            $table->string('status', 20)->default('processing')->index(); // processing | pending | approved | rejected
            $table->text('rejection_reason')->nullable();
            $table->boolean('promo_consent')->default(false);
            $table->boolean('in_showcase')->default(false)->index();
            $table->unsignedInteger('views_count')->default(0);
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('video_uploads', function (Blueprint $table) {
            $table->id();
            $table->uuid('uuid')->unique();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->string('original_name');
            $table->unsignedBigInteger('total_size');
            $table->unsignedBigInteger('received')->default(0);
            $table->json('meta')->nullable();
            $table->string('status', 20)->default('open');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        foreach (['video_uploads', 'videos', 'unavailabilities', 'packs', 'social_accounts',
            'language_talent_profile', 'niche_talent_profile', 'category_talent_profile', 'talent_profiles'] as $t) {
            Schema::dropIfExists($t);
        }
    }
};
