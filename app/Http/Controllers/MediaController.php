<?php

namespace App\Http\Controllers;

use App\Models\Video;
use App\Services\Video\VideoStorage;
use Illuminate\Http\Request;

/**
 * Fichiers images/vidéo dérivés.
 * - blurred / teaser : publics (floutés côté serveur / extraits 5 s filigranés, générés à l'avance) ;
 * - thumb : miniature nette, réservée aux comptes autorisés (middleware company.approved).
 */
class MediaController extends Controller
{
    public function __construct(protected VideoStorage $storage) {}

    public function blurred(Video $video)
    {
        return $this->storage->publicResponse($video, 'blurred_path', 'image/jpeg');
    }

    public function teaser(Video $video)
    {
        // Seulement si la vidéo est dans la vitrine avec l'accord du talent.
        abort_unless($video->in_showcase && $video->promo_consent && $video->status === Video::STATUS_APPROVED, 404);

        return $this->storage->publicResponse($video, 'teaser_path', 'video/mp4');
    }

    public function thumb(Request $request, Video $video)
    {
        abort_unless($this->storage->canWatch($video, $request->user()), 403);
        $response = $this->storage->publicResponse($video, 'thumbnail_path', 'image/jpeg');
        $response->headers->set('Cache-Control', 'private, max-age=3600');

        return $response;
    }
}
