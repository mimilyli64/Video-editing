<?php

namespace App\Notifications;

class CompanyApproved extends PlatformNotification
{
    public function subject(): string { return __('Votre accès est débloqué 🎉'); }

    public function lines(): array
    {
        return [__('Bonne nouvelle : votre compte entreprise a été validé par :agency.', ['agency' => agency_name()]), __('Vos créateurs vous attendent : découvrez votre fil « Pour vous » et votre shortlist.')];
    }

    public function actionText(): ?string { return __('Voir ma shortlist'); }
    public function actionUrl(): ?string { return route('company.home'); }
}
