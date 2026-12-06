<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Entreprises, favoris, castings, briefs, squads et demandes (CRM agence).
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('companies', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->unique()->constrained()->cascadeOnDelete();
            $table->string('name');
            $table->string('sector')->nullable();
            $table->string('website')->nullable();
            $table->string('socials')->nullable();
            $table->string('siret', 40)->nullable();
            $table->string('phone', 40)->nullable();
            $table->text('main_need')->nullable();
            $table->string('size', 20)->nullable();
            $table->string('logo_path')->nullable();
            $table->json('creator_types')->nullable();   // slugs de catégories recherchées
            $table->string('usual_budget', 30)->nullable();
            $table->string('status', 20)->default('pending')->index(); // pending | approved | rejected | suspended
            $table->text('status_reason')->nullable();
            $table->timestamp('approved_at')->nullable();
            $table->timestamp('callback_requested_at')->nullable();
            $table->boolean('onboarded')->default(false);
            $table->timestamps();
        });

        Schema::create('company_niche', function (Blueprint $table) {
            $table->foreignId('company_id')->constrained()->cascadeOnDelete();
            $table->foreignId('niche_id')->constrained()->cascadeOnDelete();
            $table->primary(['company_id', 'niche_id']);
        });

        Schema::create('favorite_lists', function (Blueprint $table) {
            $table->id();
            $table->foreignId('company_id')->constrained()->cascadeOnDelete();
            $table->string('name');
            $table->timestamps();
        });

        Schema::create('favorite_list_items', function (Blueprint $table) {
            $table->id();
            $table->foreignId('favorite_list_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->timestamps();
            $table->unique(['favorite_list_id', 'talent_profile_id']);
        });

        Schema::create('castings', function (Blueprint $table) {
            $table->id();
            $table->uuid('uuid')->unique();
            $table->foreignId('company_id')->nullable()->constrained()->nullOnDelete(); // null = publié par l'agence
            $table->string('title');
            $table->text('description');
            $table->foreignId('category_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->decimal('budget_min', 10, 2)->nullable();
            $table->decimal('budget_max', 10, 2)->nullable();
            $table->string('currency', 3)->default('EUR');
            $table->date('deadline')->nullable()->index();
            $table->string('city')->nullable();
            $table->foreignId('language_id')->nullable()->constrained()->nullOnDelete();
            $table->text('criteria')->nullable();
            $table->string('status', 20)->default('open')->index(); // draft | open | closed
            $table->boolean('is_sponsored')->default(false);
            $table->timestamp('sponsored_until')->nullable();
            $table->timestamps();
        });

        Schema::create('casting_applications', function (Blueprint $table) {
            $table->id();
            $table->foreignId('casting_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->text('message');
            $table->foreignId('video_id')->nullable()->constrained()->nullOnDelete();
            $table->string('status', 20)->default('received')->index(); // received | shortlisted | selected | rejected
            $table->unsignedInteger('position')->default(0);
            $table->timestamps();
            $table->unique(['casting_id', 'talent_profile_id']);
        });

        Schema::create('briefs', function (Blueprint $table) {
            $table->id();
            $table->foreignId('company_id')->nullable()->constrained()->cascadeOnDelete();
            $table->string('objective')->nullable();
            $table->text('product')->nullable();
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->json('categories')->nullable();
            $table->json('platforms')->nullable();
            $table->unsignedSmallInteger('videos_count')->default(1);
            $table->string('tone')->nullable();
            $table->decimal('budget', 10, 2)->nullable();
            $table->date('deadline')->nullable();
            $table->foreignId('city_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('language_id')->nullable()->constrained()->nullOnDelete();
            $table->json('shortlist')->nullable(); // [{talent_profile_id, score}]
            $table->text('ai_suggestions')->nullable();
            $table->timestamps();
        });

        Schema::create('squads', function (Blueprint $table) {
            $table->id();
            $table->uuid('uuid')->unique();
            $table->foreignId('company_id')->nullable()->constrained()->cascadeOnDelete();
            $table->string('objective', 50);
            $table->foreignId('niche_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('language_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('city_id')->nullable()->constrained()->nullOnDelete();
            $table->decimal('budget', 10, 2)->nullable();
            $table->decimal('estimated_total', 10, 2)->default(0);
            $table->string('status', 20)->default('draft'); // draft | sent
            $table->timestamps();
        });

        Schema::create('squad_members', function (Blueprint $table) {
            $table->id();
            $table->foreignId('squad_id')->constrained()->cascadeOnDelete();
            $table->string('role', 30);
            $table->foreignId('talent_profile_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('pack_id')->nullable()->constrained()->nullOnDelete();
            $table->timestamps();
        });

        // CRM de l'agence : toute demande d'entreprise passe par ici.
        Schema::create('talent_requests', function (Blueprint $table) {
            $table->id();
            $table->foreignId('company_id')->constrained()->cascadeOnDelete();
            $table->string('type', 20)->index(); // talent | assisted | squad | offer | callback
            $table->foreignId('talent_profile_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('squad_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('brief_id')->nullable()->constrained()->nullOnDelete();
            $table->foreignId('offer_id')->nullable();
            $table->text('message')->nullable();
            $table->decimal('budget', 10, 2)->nullable();
            $table->string('status', 20)->default('new')->index(); // new | in_progress | selection_sent | done | cancelled
            $table->text('admin_notes')->nullable();
            $table->foreignId('assigned_to')->nullable()->constrained('users')->nullOnDelete();
            $table->timestamps();
        });

        // Sélection de profils proposée par l'agence pour une demande.
        Schema::create('request_proposals', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_request_id')->constrained()->cascadeOnDelete();
            $table->foreignId('talent_profile_id')->constrained()->cascadeOnDelete();
            $table->text('note')->nullable();
            $table->timestamps();
        });

        Schema::create('request_activities', function (Blueprint $table) {
            $table->id();
            $table->foreignId('talent_request_id')->constrained()->cascadeOnDelete();
            $table->foreignId('user_id')->nullable()->constrained()->nullOnDelete();
            $table->string('type', 30)->default('note');
            $table->text('body');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        foreach (['request_activities', 'request_proposals', 'talent_requests', 'squad_members', 'squads', 'briefs',
            'casting_applications', 'castings', 'favorite_list_items', 'favorite_lists', 'company_niche', 'companies'] as $t) {
            Schema::dropIfExists($t);
        }
    }
};
