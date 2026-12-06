<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

/** Langue : choix en session > préférence du compte > navigateur > français. */
class SetLocale
{
    public function handle(Request $request, Closure $next): Response
    {
        $available = array_keys(config('platform.locales'));
        $locale = $request->session()->get('locale')
            ?? $request->user()?->locale
            ?? $request->getPreferredLanguage($available)
            ?? config('app.locale');

        app()->setLocale(in_array($locale, $available, true) ? $locale : config('app.locale'));

        return $next($request);
    }
}
