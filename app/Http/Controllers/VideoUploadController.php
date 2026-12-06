<?php

namespace App\Http\Controllers;

use App\Jobs\ProcessVideo;
use App\Models\Video;
use App\Models\VideoUpload;
use App\Services\Video\VideoProcessor;
use App\Services\Video\VideoStorage;
use App\Support\Settings;
use Illuminate\Http\Request;
use Illuminate\Support\Str;
use Illuminate\Validation\Rule;

/**
 * Upload fractionné (chunked) et reprenable, conçu pour les téléphones et les connexions instables.
 *   POST /talent/uploads              → crée la session d'upload
 *   GET  /talent/uploads/{uuid}       → octets déjà reçus (pour reprendre)
 *   POST /talent/uploads/{uuid}/chunk → ajoute un morceau (en-tête X-Chunk-Offset)
 *   POST /talent/uploads/{uuid}/done  → assemble, crée la vidéo et lance le traitement
 */
class VideoUploadController extends Controller
{
    protected function partPath(VideoUpload $u): string
    {
        $dir = storage_path('app/private/uploads');
        @mkdir($dir, 0775, true);

        return "$dir/{$u->uuid}.part";
    }

    protected function maxBytes(): int
    {
        return (int) Settings::get('video_max_size_mb', 100) * 1024 * 1024;
    }

    public function init(Request $request)
    {
        $profile = $request->user()->talentProfile;
        abort_unless($profile, 403);

        $data = $request->validate([
            'name' => ['required', 'string', 'max:200', 'regex:/\.(mp4|mov|m4v|webm)$/i'],
            'size' => ['required', 'integer', 'min:1000', 'max:'.$this->maxBytes()],
            'duration' => ['nullable', 'integer', 'max:'.((int) Settings::get('video_max_duration', 180) + 2)],
            'kind' => ['required', Rule::in(['showreel', 'portfolio', 'casting'])],
            'title' => ['nullable', 'string', 'max:120'],
            'niche_id' => ['nullable', 'exists:niches,id'],
            'format' => ['nullable', Rule::in(Video::FORMATS)],
            'promo_consent' => ['boolean'],
        ], [
            'size.max' => __('Vidéo trop lourde (max :mb Mo).', ['mb' => Settings::get('video_max_size_mb', 100)]),
            'duration.max' => __('Vidéo trop longue.'),
        ]);

        // Durées spécifiques : showreel 30 s, vidéo de candidature 30 s
        if (in_array($data['kind'], ['showreel', 'casting'], true) && ($data['duration'] ?? 0) > 32) {
            return response()->json(['message' => __('Cette vidéo doit durer 30 secondes maximum.')], 422);
        }

        if ($data['kind'] === 'portfolio') {
            $max = $profile->isPro() ? config('platform.videos.max_per_talent_pro') : (int) Settings::get('video_max_per_talent', 15);
            $count = $profile->videos()->where('kind', 'portfolio')->where('status', '!=', Video::STATUS_REJECTED)->count();
            if ($count >= $max) {
                return response()->json(['message' => __('Vous avez atteint la limite de :max vidéos.', ['max' => $max])], 422);
            }
        }

        $upload = VideoUpload::create([
            'uuid' => (string) Str::uuid(),
            'user_id' => $request->user()->id,
            'original_name' => $data['name'],
            'total_size' => $data['size'],
            'meta' => collect($data)->except(['name', 'size'])->all(),
        ]);
        touch($this->partPath($upload));

        return response()->json([
            'uuid' => $upload->uuid,
            'status_url' => route('uploads.status', $upload),
            'chunk_url' => route('uploads.chunk', $upload),
            'complete_url' => route('uploads.complete', $upload),
        ]);
    }

    protected function own(Request $request, VideoUpload $upload): void
    {
        abort_unless($upload->user_id === $request->user()->id && $upload->status === 'open', 404);
    }

    public function status(Request $request, VideoUpload $upload)
    {
        $this->own($request, $upload);
        clearstatcache();

        return response()->json(['received' => (int) @filesize($this->partPath($upload))]);
    }

    public function chunk(Request $request, VideoUpload $upload)
    {
        $this->own($request, $upload);
        $path = $this->partPath($upload);
        clearstatcache();
        $current = (int) @filesize($path);
        $offset = (int) $request->header('X-Chunk-Offset', -1);

        // Décalage (morceau déjà reçu ou perdu) : on indique où reprendre
        if ($offset !== $current) {
            return response()->json(['received' => $current, 'message' => 'offset mismatch'], 409);
        }

        $in = fopen('php://input', 'rb');
        $out = fopen($path, 'ab');
        $written = stream_copy_to_stream($in, $out, 8 * 1024 * 1024 + 1);
        fclose($in);
        fclose($out);
        clearstatcache();
        $received = (int) filesize($path);

        if ($written > 8 * 1024 * 1024 || $received > $upload->total_size || $received > $this->maxBytes()) {
            @unlink($path);
            $upload->update(['status' => 'failed']);

            return response()->json(['message' => __('Fichier trop volumineux.')], 413);
        }
        $upload->update(['received' => $received]);

        return response()->json(['received' => $received]);
    }

    public function complete(Request $request, VideoUpload $upload, VideoProcessor $processor, VideoStorage $storage)
    {
        $this->own($request, $upload);
        $request->validate(['thumbnail' => ['nullable', 'string', 'max:4500000']]);
        $path = $this->partPath($upload);
        clearstatcache();

        if ((int) @filesize($path) !== (int) $upload->total_size) {
            return response()->json(['message' => __('Fichier incomplet, l’envoi va reprendre.')], 409);
        }

        // Vérification du type réel du fichier (pas seulement l'extension)
        $mime = (new \finfo(FILEINFO_MIME_TYPE))->file($path);
        if (! in_array($mime, ['video/mp4', 'video/quicktime', 'video/webm', 'video/x-m4v', 'application/octet-stream'], true)) {
            @unlink($path);
            $upload->update(['status' => 'failed']);

            return response()->json(['message' => __('Ce fichier n’est pas une vidéo valide.')], 422);
        }

        $meta = $upload->meta ?? [];
        $profile = $request->user()->talentProfile;

        // Un seul showreel : l'ancien est remplacé
        if (($meta['kind'] ?? '') === 'showreel') {
            $profile->videos()->where('kind', 'showreel')->get()->each(function (Video $old) use ($storage) {
                foreach (['path', 'light_path', 'thumbnail_path', 'blurred_path', 'teaser_path'] as $f) {
                    $storage->for($old)->delete($old->{$f});
                }
                $old->delete();
            });
        }

        $video = $profile->videos()->create([
            'kind' => $meta['kind'] ?? 'portfolio',
            'title' => isset($meta['title']) ? app(\App\Services\ContactFilter::class)->filterAndReport($meta['title'], $request->user()->id, $profile, 'video_title')['text'] : null,
            'niche_id' => $meta['niche_id'] ?? null,
            'format' => $meta['format'] ?? null,
            'promo_consent' => (bool) ($meta['promo_consent'] ?? false),
            'duration' => $meta['duration'] ?? null,
            'size' => $upload->total_size,
            'disk' => $storage->driverName(),
            'status' => Video::STATUS_PROCESSING,
            'sort' => (int) $profile->videos()->max('sort') + 1,
        ]);

        $upload->update(['status' => 'done']);
        // Renommage aléatoire : le nom d'origine n'est jamais conservé
        $source = storage_path('app/private/uploads/'.Str::random(40).'.src');
        rename($path, $source);

        if ($processor->hasFfmpeg()) {
            ProcessVideo::dispatch($video, $source, $request->input('thumbnail'))->afterResponse();
        } else {
            $processor->process($video, $source, $request->input('thumbnail'));
        }

        return response()->json([
            'uuid' => $video->uuid,
            'message' => __('Vidéo envoyée ! Elle sera visible après validation par l’agence.'),
        ]);
    }
}
