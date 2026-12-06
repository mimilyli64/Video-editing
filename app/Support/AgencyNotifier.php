<?php

namespace App\Support;

use App\Models\User;
use Illuminate\Notifications\Notification;
use Illuminate\Support\Facades\Notification as NotificationFacade;

/** Envoie une notification à toute l'équipe de l'agence (admins) + à l'adresse de l'agence. */
class AgencyNotifier
{
    public static function notify(Notification $notification): void
    {
        try {
            static::send($notification);
        } catch (\Throwable $e) {
            report($e);
        }
    }

    protected static function send(Notification $notification): void
    {
        $admins = User::where('role', User::ROLE_ADMIN)->where('status', 'active')->get();
        if ($admins->isNotEmpty()) {
            NotificationFacade::send($admins, $notification);
        }
        $agencyEmail = config('platform.agency_email');
        if ($agencyEmail && ! $admins->contains('email', $agencyEmail) && method_exists($notification, 'toMail')) {
            NotificationFacade::route('mail', $agencyEmail)->notify($notification);
        }
    }
}
