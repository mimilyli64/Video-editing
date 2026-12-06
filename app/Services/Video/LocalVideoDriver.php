<?php

namespace App\Services\Video;

use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Facades\URL;
use Symfony\Component\HttpFoundation\Response;

/**
 * Pilote local : fichiers dans storage/app/private (JAMAIS dans public/).
 * Les URLs signées pointent vers VideoStreamController, qui revérifie
 * la signature, l'expiration ET l'utilisateur connecté.
 */
class LocalVideoDriver implements VideoDriver
{
    protected function disk()
    {
        return Storage::disk('local'); // racine = storage/app/private
    }

    public function put(string $localFile, string $path): void
    {
        $stream = fopen($localFile, 'r');
        $this->disk()->writeStream($path, $stream);
        if (is_resource($stream)) {
            fclose($stream);
        }
    }

    public function delete(?string $path): void
    {
        if ($path) {
            $this->disk()->delete($path);
        }
    }

    public function exists(string $path): bool
    {
        return $this->disk()->exists($path);
    }

    public function temporaryUrl(string $path, int $minutes, ?int $userId = null): string
    {
        return URL::temporarySignedRoute('videos.stream', now()->addMinutes($minutes), [
            'p' => encrypt($path),
            'u' => $userId,
        ]);
    }

    public function absolutePath(string $path): string
    {
        return $this->disk()->path($path);
    }

    public function publicResponse(string $path, string $mime): Response
    {
        abort_unless($this->exists($path), 404);

        return response()->file($this->absolutePath($path), [
            'Content-Type' => $mime,
            'Cache-Control' => 'public, max-age=86400',
            'X-Content-Type-Options' => 'nosniff',
        ]);
    }
}
