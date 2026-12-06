<?php

namespace App\Notifications;

use App\Models\Company;

/** À l'agence : une nouvelle entreprise attend sa validation (prioritaire). */
class NewCompanyRegistered extends PlatformNotification
{
    public function __construct(public Company $company) {}

    public function subject(): string { return __('Nouvelle entreprise à valider : :name', ['name' => $this->company->name]); }

    public function lines(): array
    {
        return [
            __(':name (:sector) vient de s’inscrire.', ['name' => $this->company->name, 'sector' => $this->company->sector]),
            __('Besoin principal : :need', ['need' => $this->company->main_need]),
            __('Téléphone : :phone', ['phone' => $this->company->phone]),
        ];
    }

    public function actionText(): ?string { return __('Ouvrir la file de validation'); }
    public function actionUrl(): ?string { return route('admin.companies.show', $this->company); }
    public function greeting($notifiable): string { return __('Bonjour,'); }
}
