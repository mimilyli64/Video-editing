<?php

namespace App\Notifications;

class WelcomeCompany extends PlatformNotification
{
    public function subject(): string { return __('Bienvenue sur :name !', ['name' => platform_name()]); }

    public function lines(): array
    {
        return [__('Votre compte entreprise est créé et en cours de vérification par :agency (:delay).', ['agency' => agency_name(), 'delay' => \App\Support\Settings::get('validation_delay')]), __('En attendant, vous pouvez déjà faire votre brief et préparer votre shortlist : elle sera débloquée dès la validation.')];
    }

    public function actionText(): ?string { return __('Préparer mon brief'); }
    public function actionUrl(): ?string { return route('company.home'); }
}
