<?php

namespace App\Services\Video;

use Symfony\Component\HttpFoundation\Response;

/** Contrat commun aux pilotes de stockage vidéo (local, bunny…). */
interface VideoDriver
{
    /** Envoie un fichier local vers le stockage au chemin $path. */
    public function put(string $localFile, string $path): void;

    public function delete(?string $path): void;

    public function exists(string $path): bool;

    /** URL temporaire signée (lecture protégée). */
    public function temporaryUrl(string $path, int $minutes, ?int $userId = null): string;

    /** Réponse HTTP pour un fichier « public » (miniature floutée, extrait vitrine). */
    public function publicResponse(string $path, string $mime): Response;
}
