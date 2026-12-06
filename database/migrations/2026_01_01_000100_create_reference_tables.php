<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Tables de référence gérées par l'admin : catégories, niches (= Univers),
 * langues, villes, paramètres clé/valeur et pages éditables.
 * Les libellés traduisibles sont stockés en JSON {"fr": "...", "en": "...", "ar": "..."}.
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('categories', function (Blueprint $table) {
            $table->id();
            $table->foreignId('parent_id')->nullable()->constrained('categories')->nullOnDelete();
            $table->string('slug')->unique();
            $table->json('name');
            $table->json('description')->nullable();
            $table->string('icon', 50)->nullable();
            $table->string('attribute_group', 30)->nullable(); // live | videaste | monteur | ugc | influenceur | scenariste
            $table->string('squad_role', 30)->nullable();      // rôle dans le Squad Builder
            $table->unsignedInteger('sort')->default(0);
            $table->boolean('is_active')->default(true);
            $table->timestamps();
        });

        // Les niches sont aussi les "Univers" immersifs (identité visuelle par niche).
        Schema::create('niches', function (Blueprint $table) {
            $table->id();
            $table->string('slug')->unique();
            $table->json('name');
            $table->json('tagline')->nullable();
            $table->string('icon', 50)->nullable();
            $table->string('color_primary', 9)->default('#7C3AED');
            $table->string('color_secondary', 9)->default('#EC4899');
            $table->string('color_accent', 9)->default('#F97316');
            $table->string('ambiance', 120)->nullable();
            $table->string('video_path')->nullable();   // vidéo d'ambiance (public, fournie par l'agence)
            $table->string('poster_path')->nullable();
            $table->json('best_formats')->nullable();   // formats qui marchent le mieux
            $table->boolean('is_universe')->default(true);
            $table->boolean('is_visible')->default(true);
            $table->unsignedInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('languages', function (Blueprint $table) {
            $table->id();
            $table->string('code', 10)->unique();
            $table->json('name');
            $table->unsignedInteger('sort')->default(0);
            $table->timestamps();
        });

        Schema::create('cities', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->string('region')->nullable();
            $table->string('country', 2)->default('FR');
            $table->timestamps();
            $table->index(['country', 'region']);
        });

        Schema::create('settings', function (Blueprint $table) {
            $table->id();
            $table->string('key')->unique();
            $table->json('value')->nullable();
            $table->timestamps();
        });

        Schema::create('pages', function (Blueprint $table) {
            $table->id();
            $table->string('slug')->unique(); // cgu | confidentialite | mentions-legales | faq | a-propos
            $table->json('title');
            $table->json('body')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        foreach (['pages', 'settings', 'cities', 'languages', 'niches', 'categories'] as $t) {
            Schema::dropIfExists($t);
        }
    }
};
