<?php

namespace App\Notifications;

use Illuminate\Bus\Queueable;
use Illuminate\Notifications\Messages\MailMessage;
use Illuminate\Notifications\Notification;

/**
 * Base des notifications : e-mail + notification interne (cloche).
 * Les sous-classes définissent subject(), lines(), actionText(), actionUrl().
 */
abstract class PlatformNotification extends Notification
{
    use Queueable;

    public bool $mail = true;

    abstract public function subject(): string;

    /** @return array<int, string> */
    abstract public function lines(): array;

    public function actionText(): ?string { return null; }
    public function actionUrl(): ?string { return null; }
    public function greeting($notifiable): string
    {
        return __('Bonjour :name,', ['name' => $notifiable->name ?? '']);
    }

    public function via($notifiable): array
    {
        $channels = method_exists($notifiable, 'getKey') && $notifiable->getKey() ? ['database'] : [];
        if ($this->mail) {
            $channels[] = 'mail';
        }

        return $channels;
    }

    public function toMail($notifiable): MailMessage
    {
        $m = (new MailMessage)->subject($this->subject().' · '.platform_name())->greeting($this->greeting($notifiable));
        foreach ($this->lines() as $line) {
            $m->line($line);
        }
        if ($this->actionText() && $this->actionUrl()) {
            $m->action($this->actionText(), $this->actionUrl());
        }

        return $m->salutation(__('L’équipe :agency', ['agency' => agency_name()]));
    }

    public function toArray($notifiable): array
    {
        return ['title' => $this->subject(), 'body' => $this->lines()[0] ?? '', 'url' => $this->actionUrl()];
    }
}
