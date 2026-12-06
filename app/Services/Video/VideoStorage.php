<?php

namespace App\Services\Video;

use App\Models\User;
use App\Models\Video;
use Symfony\Component\HttpFoundation\Response;

/**
 * Couche de stockage vidéo abstraite. Le pilote est choisi par VIDEO_DRIVER dans .env
 * (local | bunny) : aucun changement de code pour passer de l'un à l'autre.
 */
class VideoStorage
{
    public function __construct(protected VideoDriver $driver) {}

    public static function makeDriver(?string $name = null): VideoDriver
    {
        return match ($name ?? config('platform.videos.driver')) {
            'bunny' => new BunnyVideoDriver,
            default => new LocalVideoDriver,
        };
    }

    public function driver(): VideoDriver
    {
        return $this->driver;
    }

    public function driverName(): string
    {
        return $this->driver instanceof BunnyVideoDriver ? 'bunny' : 'local';
    }

    /** Pilote d'une vidéo donnée (une vidéo garde le pilote avec lequel elle a été stockée). */
    public function for(Video $video): VideoDriver
    {
        return $video->disk === $this->driverName() ? $this->driver : static::makeDriver($video->disk);
    }

    /**
     * URL signée de lecture. Lève 403 si l'utilisateur n'a pas le droit de voir les talents
     * (sauf le talent propriétaire de la vidéo).
     */
    public function signedUrl(Video $video, ?User $user, string $variant = 'full'): string
    {
        abort_unless($this->canWatch($video, $user), 403);

        $path = match ($variant) {
            'light' => $video->light_path ?: $video->path,
            default => $video->path,
        };
        abort_unless($path, 404);

        return $this->for($video)->temporaryUrl($path, (int) config('platform.videos.signed_url_minutes', 5), $user?->id);
    }

    public function canWatch(Video $video, ?User $user): bool
    {
        if (! $user || $user->isSuspended()) {
            return false;
        }
        if ($user->isStaff()) {
            return true;
        }
        if ($user->isTalent()) {
            return $video->talentProfile?->user_id === $user->id;
        }

        // Entreprise : validée ET vidéo approuvée d'un talent publié
        return $user->isApprovedCompany()
            && $video->status === Video::STATUS_APPROVED
            && $video->talentProfile?->status === \App\Models\TalentProfile::STATUS_PUBLISHED;
    }

    public function publicResponse(Video $video, string $field, string $mime): Response
    {
        $path = $video->{$field};
        abort_unless($path, 404);

        return $this->for($video)->publicResponse($path, $mime);
    }
}
