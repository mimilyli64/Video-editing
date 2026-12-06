<?php

use App\Support\Settings;

if (! function_exists('money')) {
    /** Formate un montant : money(80) → « 80 € », money(5000, 'DZD') → « 5 000 DA ». */
    function money($amount, ?string $currency = null): string
    {
        $currency ??= Settings::get('default_currency', 'EUR');
        $symbol = config("platform.currencies.$currency", $currency);
        $n = number_format((float) $amount, fmod((float) $amount, 1) ? 2 : 0, ',', "\u{202F}");

        return $currency === 'USD' ? $symbol.$n : $n."\u{00A0}".$symbol;
    }
}

if (! function_exists('is_rtl')) {
    function is_rtl(): bool
    {
        return in_array(app()->getLocale(), config('platform.rtl_locales', []), true);
    }
}

if (! function_exists('platform_name')) {
    function platform_name(): string
    {
        return config('platform.name');
    }
}

if (! function_exists('agency_name')) {
    function agency_name(): string
    {
        return config('platform.agency_name');
    }
}

if (! function_exists('whatsapp_link')) {
    /** Lien WhatsApp VERS L'AGENCE uniquement (jamais vers un talent). */
    function whatsapp_link(string $text = ''): ?string
    {
        $n = preg_replace('/\D/', '', (string) Settings::get('agency_whatsapp'));

        return $n ? 'https://wa.me/'.$n.($text ? '?text='.rawurlencode($text) : '') : null;
    }
}

if (! function_exists('notify_safely')) {
    /**
     * Envoie une notification sans jamais faire échouer l'action en cours
     * (ex. SMTP mal configuré sur l'hébergement) : l'erreur est simplement journalisée.
     */
    function notify_safely($notifiable, \Illuminate\Notifications\Notification $notification): void
    {
        try {
            $notifiable->notify($notification);
        } catch (\Throwable $e) {
            report($e);
        }
    }
}
