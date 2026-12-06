<?php

use App\Http\Controllers\AccountController;
use App\Http\Controllers\Auth\LoginController;
use App\Http\Controllers\Auth\PasswordController;
use App\Http\Controllers\Auth\RegisterController;
use App\Http\Controllers\Auth\VerificationController;
use App\Http\Controllers\HomeController;
use App\Http\Controllers\NotificationController;
use App\Http\Controllers\PublicController;
use App\Livewire\Company\CastingBoard as CompanyCastingBoard;
use App\Livewire\Company\Castings as CompanyCastings;
use App\Livewire\Company\Explore as CompanyExplore;
use App\Livewire\Company\Favorites as CompanyFavorites;
use App\Livewire\Company\Home as CompanyHome;
use App\Livewire\Company\ProfileForm as CompanyProfileForm;
use App\Livewire\Company\Requests as CompanyRequests;
use App\Livewire\Talent\Applications as TalentApplications;
use App\Livewire\Talent\CastingShow as TalentCastingShow;
use App\Livewire\Talent\Castings as TalentCastings;
use App\Livewire\Company\TalentShow as CompanyTalentShow;
use App\Http\Controllers\Talent\DashboardController as TalentDashboard;
use App\Http\Controllers\VideoUploadController;
use App\Livewire\Talent\Availability as TalentAvailability;
use App\Livewire\Talent\ProfileEditor;
use App\Livewire\Talent\Videos as TalentVideos;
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
Route::get('/categories/{category}', [PublicController::class, 'category'])->name('categories.show');
Route::get('/simulateur', $soon)->name('simulator');
Route::get('/squad-builder', $soon)->name('squad.demo');
Route::get('/offres', $soon)->name('offers.index');
Route::get('/pour-les-entreprises', $soon)->name('companies.landing');
Route::get('/pour-les-talents', $soon)->name('talents.landing');
Route::get('/castings', $soon)->name('castings.index');
Route::get('/pages/{slug}', [PublicController::class, 'page'])->name('pages.show');
Route::get('/contact', $soon)->name('contact');

// ─── Authentification ─────────────────────────────────────────
Route::middleware('guest')->group(function () {
    Route::get('/connexion', [LoginController::class, 'show'])->name('login');
    Route::post('/connexion', [LoginController::class, 'store'])->middleware('throttle:auth');
    Route::get('/inscription/talent', [RegisterController::class, 'talentForm'])->name('register.talent');
    Route::post('/inscription/talent', [RegisterController::class, 'storeTalent'])->middleware('throttle:register');
    Route::get('/inscription/entreprise', [RegisterController::class, 'companyForm'])->name('register.company');
    Route::post('/inscription/entreprise', [RegisterController::class, 'storeCompany'])->middleware('throttle:register');
    Route::get('/mot-de-passe-oublie', [PasswordController::class, 'request'])->name('password.request');
    Route::post('/mot-de-passe-oublie', [PasswordController::class, 'email'])->middleware('throttle:forms')->name('password.email');
    Route::get('/reinitialiser/{token}', [PasswordController::class, 'reset'])->name('password.reset');
    Route::post('/reinitialiser', [PasswordController::class, 'update'])->name('password.update');
});

Route::middleware('auth')->group(function () use ($soon) {
    Route::post('/deconnexion', [LoginController::class, 'destroy'])->name('logout');
    Route::get('/email/verification', [VerificationController::class, 'notice'])->name('verification.notice');
    Route::get('/email/verification/{id}/{hash}', [VerificationController::class, 'verify'])->middleware(['signed', 'throttle:6,1'])->name('verification.verify');
    Route::post('/email/verification', [VerificationController::class, 'send'])->middleware('throttle:6,1')->name('verification.send');

    Route::get('/compte', [AccountController::class, 'edit'])->name('account.edit');
    Route::put('/compte', [AccountController::class, 'update'])->name('account.update');
    Route::put('/compte/mot-de-passe', [AccountController::class, 'password'])->name('account.password');
    Route::get('/compte/export', [AccountController::class, 'export'])->name('account.export');
    Route::delete('/compte', [AccountController::class, 'destroy'])->name('account.destroy');
    Route::get('/notifications', [NotificationController::class, 'index'])->name('notifications.index');
    Route::get('/messages', $soon)->name('messages.index');
});

// ─── Espace talent ────────────────────────────────────────────
Route::middleware(['auth', 'role:talent'])->prefix('talent')->name('talent.')->group(function () use ($soon) {
    Route::get('/', TalentDashboard::class)->name('dashboard');
    Route::get('/onboarding', ProfileEditor::class)->defaults('mode', 'wizard')->name('onboarding');
    Route::get('/profil', ProfileEditor::class)->defaults('mode', 'edit')->name('profile');
    Route::get('/packs', fn () => redirect()->route('talent.profile', ['step' => 5]))->name('packs');
    Route::get('/videos', TalentVideos::class)->name('videos');
    Route::get('/disponibilites', TalentAvailability::class)->name('availability');
    Route::get('/castings', TalentCastings::class)->name('castings');
    Route::get('/castings/{casting}', TalentCastingShow::class)->name('castings.show');
    Route::get('/candidatures', TalentApplications::class)->name('applications');
    Route::get('/avis', $soon)->name('reviews');
    Route::get('/statistiques', $soon)->name('stats');
    Route::get('/pro', $soon)->name('pro');
});

// Upload vidéo fractionné (talents)
Route::middleware(['auth', 'role:talent', 'throttle:uploads'])->prefix('talent/uploads')->name('uploads.')->group(function () {
    Route::post('/', [VideoUploadController::class, 'init'])->name('init');
    Route::get('/{upload}', [VideoUploadController::class, 'status'])->name('status');
    Route::post('/{upload}/chunk', [VideoUploadController::class, 'chunk'])->name('chunk');
    Route::post('/{upload}/done', [VideoUploadController::class, 'complete'])->name('complete');
});

// ─── Espace entreprise (étape 5) ──────────────────────────────
Route::middleware(['auth', 'role:entreprise'])->prefix('entreprise')->name('company.')->group(function () use ($soon) {
    Route::get('/', CompanyHome::class)->name('home');
    Route::get('/onboarding', CompanyProfileForm::class)->defaults('mode', 'onboarding')->name('onboarding');
    Route::get('/mon-entreprise', CompanyProfileForm::class)->defaults('mode', 'edit')->name('profile');
    Route::get('/demande-accompagnee', $soon)->name('assisted');
    Route::get('/castings', CompanyCastings::class)->name('castings');
    Route::get('/demandes', CompanyRequests::class)->name('requests');

    // ⚠️ Règle n°1 : réservé aux entreprises VALIDÉES
    Route::middleware('company.approved')->group(function () {
        Route::get('/explorer', CompanyExplore::class)->name('explore');
        Route::get('/talents/{talent}', CompanyTalentShow::class)->name('talent');
        Route::get('/favoris', CompanyFavorites::class)->name('favorites');
        Route::get('/castings/{casting}/candidatures', CompanyCastingBoard::class)->name('castings.board');
    });
});

// ─── Back-office (étape 8) ────────────────────────────────────
Route::middleware(['auth', 'role:staff'])->prefix('admin')->name('admin.')->group(function () use ($soon) {
    Route::get('/', $soon)->name('dashboard');
    Route::get('/entreprises/{company}', $soon)->name('companies.show');
    Route::get('/talents/{talent}', $soon)->name('talents.show');
    Route::get('/demandes/{request}', $soon)->name('requests.show');
});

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
