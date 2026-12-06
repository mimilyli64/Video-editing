<?php

/*
|--------------------------------------------------------------------------
| Configuration de la plateforme
|--------------------------------------------------------------------------
| Valeurs par défaut. La plupart sont modifiables ensuite depuis le
| back-office (table `settings`, via App\Support\Settings).
*/

return [
    'name' => env('PLATFORM_NAME', 'Talent X'),
    'agency_name' => env('AGENCY_NAME', 'Talent X Agency'),
    'agency_email' => env('AGENCY_EMAIL', env('MAIL_FROM_ADDRESS', 'contact@example.com')),
    'agency_phone' => env('AGENCY_PHONE', ''),
    'agency_whatsapp' => env('AGENCY_WHATSAPP', ''), // numéro international sans + ni espaces, ex. 33612345678
    'agency_address' => env('AGENCY_ADDRESS', ''),
    'agency_siret' => env('AGENCY_SIRET', ''),

    'currencies' => ['EUR' => '€', 'DZD' => 'DA', 'USD' => '$'],
    'default_currency' => env('DEFAULT_CURRENCY', 'EUR'),

    'locales' => ['fr' => 'Français', 'en' => 'English', 'ar' => 'العربية'],
    'rtl_locales' => ['ar'],

    // Vidéos (modifiables par l'admin)
    'videos' => [
        'driver' => env('VIDEO_DRIVER', 'local'), // local | bunny | s3
        'max_size_mb' => (int) env('VIDEO_MAX_SIZE_MB', 100),
        'max_duration' => (int) env('VIDEO_MAX_DURATION', 180),
        'max_per_talent' => (int) env('VIDEO_MAX_PER_TALENT', 15),
        'max_per_talent_pro' => 30,
        'chunk_size_mb' => 2,
        'signed_url_minutes' => (int) env('VIDEO_SIGNED_URL_MINUTES', 5),
        'teaser_seconds' => 5,
        'ffmpeg_path' => env('FFMPEG_PATH', 'ffmpeg'),
        'ffprobe_path' => env('FFPROBE_PATH', 'ffprobe'),
    ],

    'bunny' => [
        'library_id' => env('BUNNY_LIBRARY_ID'),
        'api_key' => env('BUNNY_API_KEY'),
        'cdn_host' => env('BUNNY_CDN_HOST'),            // ex. vz-xxxx.b-cdn.net
        'token_key' => env('BUNNY_TOKEN_KEY'),           // clé d'authentification par jeton (URLs signées)
        'storage_zone' => env('BUNNY_STORAGE_ZONE'),
        'storage_password' => env('BUNNY_STORAGE_PASSWORD'),
        'storage_region' => env('BUNNY_STORAGE_REGION', ''), // '' = Falkenstein, 'uk', 'ny', 'la', 'sg'...
        'pull_zone' => env('BUNNY_PULL_ZONE'),           // ex. talentx.b-cdn.net
    ],

    'matching' => [
        // Pondérations par défaut (total libre, le score est normalisé en %)
        'weights' => [
            'niche' => 25, 'category' => 20, 'language' => 12, 'location' => 10,
            'budget' => 13, 'availability' => 8, 'rating' => 7, 'verified' => 5,
        ],
    ],

    'business' => [
        'commission_rate' => 20,
        'tax_rate' => (float) env('INVOICE_TAX_RATE', 20),
        'boost_price' => 29,
        'boost_days' => 7,
        'sponsored_casting_price' => 49,
        'sponsored_casting_days' => 14,
        'stripe_enabled' => (bool) env('STRIPE_ENABLED', false),
        'stripe_secret' => env('STRIPE_SECRET'),
        'stripe_webhook_secret' => env('STRIPE_WEBHOOK_SECRET'),
        'bank_details' => env('AGENCY_BANK_DETAILS', ''),
    ],

    'ai' => [
        'enabled' => (bool) env('AI_ASSISTANT_ENABLED', false),
        'api_key' => env('AI_API_KEY'),
        'model' => env('AI_MODEL', 'claude-sonnet-5-5'),
    ],

    'install_token' => env('INSTALL_TOKEN'), // route d'installation sans SSH (voir DEPLOIEMENT_HOSTINGER.md)
];
