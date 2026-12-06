<?php

namespace App\Providers;

use App\Models\User;
use App\Services\Video\VideoDriver;
use App\Services\Video\VideoStorage;
use Illuminate\Cache\RateLimiting\Limit;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Gate;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        // Pilote vidéo choisi via VIDEO_DRIVER (local | bunny)
        $this->app->singleton(VideoDriver::class, fn () => VideoStorage::makeDriver());
        $this->app->singleton(VideoStorage::class, fn ($app) => new VideoStorage($app->make(VideoDriver::class)));
    }

    public function boot(): void
    {
        // Back-office : admin et modérateur ; certaines actions réservées à l'admin.
        Gate::define('staff', fn (User $u) => $u->isStaff());
        Gate::define('admin', fn (User $u) => $u->isAdmin());

        RateLimiter::for('auth', fn (Request $r) => Limit::perMinute(6)->by(strtolower((string) $r->input('email')).'|'.$r->ip()));
        RateLimiter::for('register', fn (Request $r) => Limit::perHour(10)->by($r->ip()));
        RateLimiter::for('forms', fn (Request $r) => Limit::perMinute(5)->by($r->user()?->id ?: $r->ip()));
        RateLimiter::for('uploads', fn (Request $r) => Limit::perMinute(240)->by($r->user()?->id ?: $r->ip()));
    }
}
