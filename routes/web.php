<?php

use App\Http\Controllers\HomeController;
use App\Http\Controllers\MediaController;
use App\Http\Controllers\VideoPlayController;
use App\Http\Controllers\VideoStreamController;
use Illuminate\Support\Facades\Route;

/*
|--------------------------------------------------------------------------
| Routes web — Talent X
|--------------------------------------------------------------------------
| ⚠️ Règle n°1 : toute route qui expose un talent, une vidéo complète ou une miniature
| nette DOIT être dans un groupe protégé par `company.approved`.
*/

// Placeholder temporaire pour les pages des étapes suivantes
$soon = fn () => view('placeholder');

// ─── Public ───────────────────────────────────────────────────
Route::get('/', HomeController::class)->name('home');
Route::get('/langue/{locale}', function (string $locale) {
    abort_unless(array_key_exists($locale, config('platform.locales')), 404);
    session(['locale' => $locale]);
    auth()->user()?->update(['locale' => $locale]);

    return back();
})->name('locale.switch');

Route::get('/univers', $soon)->name('universes.index');
Route::get('/univers/{niche}', $soon)->name('universes.show');
Route::get('/categories/{category}', $soon)->name('categories.show');
Route::get('/simulateur', $soon)->name('simulator');
Route::get('/squad-builder', $soon)->name('squad.demo');
Route::get('/offres', $soon)->name('offers.index');
Route::get('/pour-les-entreprises', $soon)->name('companies.landing');
Route::get('/pour-les-talents', $soon)->name('talents.landing');
Route::get('/castings', $soon)->name('castings.index');
Route::get('/pages/{slug}', $soon)->name('pages.show');
Route::get('/contact', $soon)->name('contact');

// Auth (étape 3)
Route::get('/connexion', $soon)->name('login');
Route::get('/inscription/talent', $soon)->name('register.talent');
Route::get('/inscription/entreprise', $soon)->name('register.company');
Route::get('/talent', $soon)->name('talent.dashboard');
Route::get('/entreprise', $soon)->name('company.home');
Route::get('/admin', $soon)->name('admin.dashboard');

// ─── Médias ───────────────────────────────────────────────────
// Publics : miniatures floutées côté serveur et extraits vitrine (fichiers séparés)
Route::get('/m/flou/{video}', [MediaController::class, 'blurred'])->name('media.blurred');
Route::get('/m/extrait/{video}', [MediaController::class, 'teaser'])->name('media.teaser');

// Protégés : comptes validés uniquement (talents : leurs propres vidéos)
Route::middleware(['auth', 'company.approved:talents'])->group(function () {
    Route::get('/m/miniature/{video}', [MediaController::class, 'thumb'])->name('media.thumb');
    Route::get('/v/{video}/lecture', [VideoPlayController::class, 'play'])->middleware('throttle:120,1')->name('videos.play');
    Route::post('/v/{video}/vue', [VideoPlayController::class, 'view'])->middleware('signed')->name('videos.view');
    Route::get('/v/flux', VideoStreamController::class)->name('videos.stream');
});
