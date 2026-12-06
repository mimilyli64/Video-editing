<?php

namespace App\Http\Controllers;

use App\Services\Video\LocalVideoDriver;
use Illuminate\Http\Request;

/**
 * Diffusion des fichiers du pilote local.
 * Exige : signature valide et non expirée + même utilisateur connecté que celui pour qui l'URL a été signée.
 * Supporte les requêtes « Range » (lecture progressive sur mobile).
 */
class VideoStreamController extends Controller
{
    public function __invoke(Request $request, LocalVideoDriver $driver)
    {
        abort_unless($request->hasValidSignature(), 403);
        abort_unless($request->user() && (int) $request->query('u') === $request->user()->id, 403);

        try {
            $path = decrypt($request->query('p'));
        } catch (\Throwable) {
            abort(403);
        }
        abort_unless(is_string($path) && str_starts_with($path, 'videos/') && $driver->exists($path), 404);

        return response()->file($driver->absolutePath($path), [
            'Content-Type' => 'video/mp4',
            'Content-Disposition' => 'inline',
            'Cache-Control' => 'private, no-store',
            'X-Content-Type-Options' => 'nosniff',
        ]);
    }
}
