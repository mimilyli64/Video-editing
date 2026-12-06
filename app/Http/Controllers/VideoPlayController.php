<?php

namespace App\Http\Controllers;

use App\Models\Video;
use App\Services\Video\VideoStorage;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\URL;

/**
 * Lecture protégée : renvoie une URL signée qui expire, uniquement aux comptes autorisés.
 * Le lecteur (resources/js/player.js) l'appelle au moment de la lecture.
 */
class VideoPlayController extends Controller
{
    public function play(Request $request, Video $video, VideoStorage $storage)
    {
        $variant = $request->query('v') === 'light' ? 'light' : 'full';

        return response()->json([
            'url' => $storage->signedUrl($video, $request->user(), $variant),
            'view' => URL::temporarySignedRoute('videos.view', now()->addMinutes(30), $video),
        ])->header('Cache-Control', 'no-store');
    }

    /** Comptabilise une vue (statistiques talent + affinage du fil). */
    public function view(Request $request, Video $video, VideoStorage $storage)
    {
        abort_unless($storage->canWatch($video, $request->user()), 403);
        $user = $request->user();

        // Une vue par utilisateur et par vidéo toutes les 30 minutes
        $recent = DB::table('video_views')->where('video_id', $video->id)->where('user_id', $user->id)
            ->where('created_at', '>', now()->subMinutes(30))->exists();
        if (! $recent && ! $user->isStaff() && $video->talentProfile->user_id !== $user->id) {
            DB::table('video_views')->insert(['video_id' => $video->id, 'user_id' => $user->id, 'created_at' => now()]);
            $video->increment('views_count');
        }

        return response()->noContent();
    }
}
