<?php

namespace App\Support;

use App\Models\Setting;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Schema;

/**
 * Paramètres de la plateforme modifiables par l'admin.
 * Lit d'abord la table `settings`, puis retombe sur la valeur par défaut.
 *
 *   Settings::get('validation_delay', '24 h ouvrées')
 *   Settings::set('messaging_agency_only', true)
 */
class Settings
{
    /** Valeurs par défaut de tous les paramètres éditables. */
    public static function defaults(): array
    {
        return [
            'validation_delay' => 'sous 24 h ouvrées en moyenne',
            'messaging_agency_only' => true,          // les entreprises n'écrivent qu'à l'agence
            'video_max_size_mb' => config('platform.videos.max_size_mb'),
            'video_max_duration' => config('platform.videos.max_duration'),
            'video_max_per_talent' => config('platform.videos.max_per_talent'),
            'matching_weights' => config('platform.matching.weights'),
            'commission_rate' => config('platform.business.commission_rate'),
            'feature_subscriptions' => true,
            'feature_offers' => true,
            'feature_talent_pro' => true,
            'feature_boosts' => true,
            'feature_sponsored_castings' => true,
            'feature_stripe' => config('platform.business.stripe_enabled'),
            'boost_price' => config('platform.business.boost_price'),
            'sponsored_casting_price' => config('platform.business.sponsored_casting_price'),
            'agency_whatsapp' => config('platform.agency_whatsapp'),
            'agency_phone' => config('platform.agency_phone'),
            'default_currency' => config('platform.default_currency'),
        ];
    }

    public static function all(): array
    {
        $stored = Cache::rememberForever('platform_settings', function () {
            try {
                if (! Schema::hasTable('settings')) {
                    return [];
                }

                return Setting::pluck('value', 'key')->all();
            } catch (\Throwable) {
                return [];
            }
        });

        return array_replace(static::defaults(), $stored);
    }

    public static function get(string $key, $default = null)
    {
        return static::all()[$key] ?? $default;
    }

    public static function set(string $key, $value): void
    {
        Setting::updateOrCreate(['key' => $key], ['value' => $value]);
        Cache::forget('platform_settings');
    }

    public static function enabled(string $feature): bool
    {
        return (bool) static::get('feature_'.$feature, false);
    }
}
