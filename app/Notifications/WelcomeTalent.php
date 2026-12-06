<?php

namespace App\Notifications;

class WelcomeTalent extends PlatformNotification
{
    public function subject(): string { return __('Bienvenue sur :name !', ['name' => platform_name()]); }

    public function lines(): array
    {
        return [__('Votre compte talent est créé. Complétez votre profil en 5 étapes : catégorie, niches, infos, vidéos et packs.'), __('Une fois votre profil envoyé, l’agence le vérifie avant publication. Vos coordonnées ne sont jamais visibles par les marques.')];
    }

    public function actionText(): ?string { return __('Compléter mon profil'); }
    public function actionUrl(): ?string { return route('talent.onboarding'); }
}
