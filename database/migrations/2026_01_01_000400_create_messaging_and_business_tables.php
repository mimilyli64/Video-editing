<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Messagerie supervisée, alertes de contournement, missions, avis,
 * modèle économique (plans, abonnements, offres, commandes, factures, boosts),
 * contenus marketing (études de cas, témoignages, logos) et statistiques.
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('conversations', function (Blueprint $table) {
            $table->id();
            $table->string('subject')->nullable();
            $table->string('type', 30)->default('company_agency'); // company_agency | talent_agency | company_talent
            $table->foreignId('company_id')->nullable()->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->nullable()->constrained()->cascadeOnDelete();
            $table->boolean('is_blocked')->default(false);
            $table->timestamp('last_message_at')->nullable()->index();
            $table->timestamps();
        });

        Schema::create('conversation_participants', function (Blueprint $table) {
            $table->id();
            $table->foreignId('conversation_id')->constrained()->cascadeOnDelete();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->timestamp('last_read_at')->nullable();
            $table->unique(['conversation_id', 'user_id']);
        });

        Schema::create('messages', function (Blueprint $table) {
            $table->id();
            $table->foreignId('conversation_id')->constrained()->cascadeOnDelete();
            $table->foreignId('user_id')->nullable()->constrained()->nullOnDelete();
            $table->text('body');                       // version filtrée (affichée)
            $table->text('original_body')->nullable();  // version brute, visible uniquement par l'admin
            $table->boolean('flagged')->default(false);
            $table->timestamps();
        });

        Schema::create('contact_alerts', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->nullable()->constrained()->cascadeOnDelete();
            $table->nullableMorphs('source'); // message, talent_profile (bio), pack...
            $table->string('field', 50)->nullable();
            $table->text('excerpt');
            $table->json('detected');
            $table->string('status', 20)->default('open')->index(); // open | reviewed
            $table->timestamps();
        });

        Schema::create('missions', function (Blueprint $table) {
            $table->id();
            $table->uuid('uuid')->unique();
            $table->foreignId('company_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_request_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('category_id')->nullable()->constrained()->nullOnDelete();
            $table->string('title');
            $table->decimal('client_amount', 10, 2);
            $table->decimal('talent_amount', 10, 2);
            $table->decimal('margin', 10, 2);
            $table->decimal('commission_rate', 5, 2);
            $table->string('currency', 3)->default('EUR');
            $table->string('status', 20)->default('planned')->index(); // planned | in_progress | completed | cancelled
            $table->date('starts_on')->nullable();
            $table->timestamp('completed_at')->nullable();
            $table->timestamps();
        });

        Schema::create('reviews', function (Blueprint $table) {
            $table->id();
            $table->foreignId('mission_id')->unique()->constrained()->cascadeOnDelete();
            $table->foreignId('company_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->unsignedTinyInteger('rating');
            $table->text('comment')->nullable();
            $table->string('status', 20)->default('published')->index(); // published | hidden
            $table->timestamps();
        });

        Schema::create('plans', function (Blueprint $table) {
            $table->id();
            $table->string('slug')->unique();
            $table->string('audience', 20)->default('company'); // company | talent
            $table->json('name');
            $table->json('features')->nullable();
            $table->decimal('price', 10, 2)->default(0);
            $table->string('currency', 3)->default('EUR');
            $table->string('interval', 10)->default('month');
            $table->json('quotas')->nullable(); // {requests_per_month, castings_per_month, squad_full, priority, account_manager, max_videos, featured}
            $table->string('stripe_price_id')->nullable();
            $table->boolean('is_active')->default(true);
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('subscriptions', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->foreignId('plan_id')->constrained()->cascadeOnDelete();
            $table->string('status', 20)->default('active'); // pending | active | cancelled | expired
            $table->string('payment_method', 20)->default('manual'); // manual | stripe
            $table->string('stripe_id')->nullable();
            $table->timestamp('starts_at')->nullable();
            $table->timestamp('ends_at')->nullable();
            $table->timestamps();
        });

        Schema::create('offers', function (Blueprint $table) {
            $table->id();
            $table->string('slug')->unique();
            $table->json('title');
            $table->json('description')->nullable();
            $table->json('includes')->nullable();
            $table->decimal('price', 10, 2);
            $table->string('currency', 3)->default('EUR');
            $table->string('image_path')->nullable();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->boolean('is_active')->default(true);
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('orders', function (Blueprint $table) {
            $table->id();
            $table->uuid('uuid')->unique();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->string('type', 30); // offer | plan | boost | sponsored_casting
            $table->nullableMorphs('orderable');
            $table->string('label');
            $table->decimal('amount', 10, 2);
            $table->string('currency', 3)->default('EUR');
            $table->string('status', 20)->default('pending')->index(); // pending | paid | cancelled
            $table->string('payment_method', 20)->default('manual');
            $table->string('stripe_session_id')->nullable();
            $table->timestamp('paid_at')->nullable();
            $table->timestamps();
        });

        Schema::create('invoices', function (Blueprint $table) {
            $table->id();
            $table->string('number')->unique();
            $table->string('type', 10)->default('invoice'); // quote | invoice
            $table->foreignId('user_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('mission_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('order_id')->nullable()->constrained()->nullOnDelete();
            $table->json('customer'); // snapshot client
            $table->json('items');    // [{label, qty, unit_price}]
            $table->decimal('subtotal', 10, 2);
            $table->decimal('tax_rate', 5, 2)->default(0);
            $table->decimal('tax', 10, 2)->default(0);
            $table->decimal('total', 10, 2);
            $table->string('currency', 3)->default('EUR');
            $table->string('status', 20)->default('issued'); // draft | issued | paid | cancelled
            $table->date('issued_on');
            $table->date('due_on')->nullable();
            $table->timestamp('paid_at')->nullable();
            $table->timestamps();
        });

        Schema::create('boosts', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('order_id')->nullable()->constrained()->nullOnDelete();
            $table->timestamp('starts_at');
            $table->timestamp('ends_at')->index();
            $table->timestamps();
        });

        Schema::create('case_studies', function (Blueprint $table) {
            $table->id();
            $table->json('title');
            $table->string('brand')->nullable();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->json('headline');  // "1,2 M de vues avec 6 vidéos UGC"
            $table->json('body')->nullable();
            $table->string('metric_value', 30)->nullable();
            $table->string('image_path')->nullable();
            $table->boolean('is_published')->default(true);
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('testimonials', function (Blueprint $table) {
            $table->id();
            $table->string('author');
            $table->string('role')->nullable();
            $table->string('company')->nullable();
            $table->json('quote');
            $table->string('logo_path')->nullable();
            $table->boolean('is_published')->default(true);
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('partner_logos', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->string('logo_path')->nullable();
            $table->unsignedTinyInteger('sort')->default(0);
            $table->timestamps();
        });

        // Statistiques : entonnoir de conversion et vues.
        Schema::create('analytics_events', function (Blueprint $table) {
            $table->id();
            $table->string('event', 40)->index(); // visit | signup_company | signup_talent | company_approved | talent_request
            $table->foreignId('user_id')->nullable()->constrained()->nullOnDelete();
            $table->string('visitor', 64)->nullable()->index();
            $table->json('meta')->nullable();
            $table->timestamp('created_at')->index();
        });

        Schema::create('video_views', function (Blueprint $table) {
            $table->id();
            $table->foreignId('video_id')->constrained()->cascadeOnDelete();
            $table->foreignId('user_id')->nullable()->constrained()->nullOnDelete();
            $table->timestamp('created_at')->index();
        });

        Schema::create('profile_views', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->foreignId('user_id')->nullable()->constrained()->nullOnDelete();
            $table->timestamp('created_at')->index();
        });

        Schema::create('notifications', function (Blueprint $table) {
            $table->uuid('id')->primary();
            $table->string('type');
            $table->morphs('notifiable');
            $table->text('data');
            $table->timestamp('read_at')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        foreach (['notifications', 'profile_views', 'video_views', 'analytics_events', 'partner_logos', 'testimonials',
            'case_studies', 'boosts', 'invoices', 'orders', 'offers', 'subscriptions', 'plans', 'reviews', 'missions',
            'contact_alerts', 'messages', 'conversation_participants', 'conversations'] as $t) {
            Schema::dropIfExists($t);
        }
    }
};
