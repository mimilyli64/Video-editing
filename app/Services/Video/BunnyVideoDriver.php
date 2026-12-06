<?php

namespace App\Services\Video;

use Illuminate\Support\Facades\Http;
use RuntimeException;
use Symfony\Component\HttpFoundation\Response;

/**
 * Pilote Bunny.net (recommandé en production) :
 * - fichiers envoyés dans une « Storage Zone » privée ;
 * - lus via une « Pull Zone » avec l'authentification par jeton activée
 *   (URLs signées qui expirent, cf. https://docs.bunny.net/docs/cdn-token-authentication).
 * Configuration dans .env : BUNNY_STORAGE_ZONE, BUNNY_STORAGE_PASSWORD, BUNNY_STORAGE_REGION,
 * BUNNY_PULL_ZONE, BUNNY_TOKEN_KEY.
 */
class BunnyVideoDriver implements VideoDriver
{
    protected array $c;

    public function __construct()
    {
        $this->c = config('platform.bunny');
    }

    protected function storageUrl(string $path): string
    {
        $host = ($this->c['storage_region'] ? $this->c['storage_region'].'.' : '').'storage.bunnycdn.com';

        return "https://{$host}/{$this->c['storage_zone']}/".ltrim($path, '/');
    }

    public function put(string $localFile, string $path): void
    {
        $res = Http::withHeaders(['AccessKey' => $this->c['storage_password']])
            ->withBody(fopen($localFile, 'r'), 'application/octet-stream')
            ->timeout(600)
            ->put($this->storageUrl($path));

        if (! $res->successful()) {
            throw new RuntimeException('Bunny upload failed: '.$res->status());
        }
    }

    public function delete(?string $path): void
    {
        if ($path) {
            Http::withHeaders(['AccessKey' => $this->c['storage_password']])->delete($this->storageUrl($path));
        }
    }

    public function exists(string $path): bool
    {
        return Http::withHeaders(['AccessKey' => $this->c['storage_password']])->head($this->storageUrl($path))->successful();
    }

    public function temporaryUrl(string $path, int $minutes, ?int $userId = null): string
    {
        $urlPath = '/'.ltrim($path, '/');
        $expires = now()->addMinutes($minutes)->timestamp;
        // Jeton SHA256 Bunny : base64url(sha256(clé + chemin + expiration))
        $token = rtrim(strtr(base64_encode(hash('sha256', $this->c['token_key'].$urlPath.$expires, true)), '+/', '-_'), '=');

        return "https://{$this->c['pull_zone']}{$urlPath}?token={$token}&expires={$expires}";
    }

    public function publicResponse(string $path, string $mime): Response
    {
        // Fichiers non sensibles (flous / extraits filigranés) : redirection vers une URL signée longue.
        return redirect()->away($this->temporaryUrl($path, 60 * 24));
    }
}
