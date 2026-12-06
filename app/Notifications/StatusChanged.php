<?php

namespace App\Notifications;

/**
 * Notification générique de changement de statut (profil, vidéo, candidature, demande…).
 * Usage : new StatusChanged('Votre vidéo a été validée', ['…'], 'Voir', $url)
 */
class StatusChanged extends PlatformNotification
{
    public function __construct(
        public string $title,
        public array $body = [],
        public ?string $cta = null,
        public ?string $url = null,
        bool $mail = true,
    ) {
        $this->mail = $mail;
    }

    public function subject(): string { return $this->title; }
    public function lines(): array { return $this->body ?: [$this->title]; }
    public function actionText(): ?string { return $this->cta; }
    public function actionUrl(): ?string { return $this->url; }
}
