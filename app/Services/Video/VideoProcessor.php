<?php

namespace App\Services\Video;

use App\Models\Video;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Str;
use Symfony\Component\Process\Process;

/**
 * Traitement d'une vidéo uploadée.
 *
 * Avec FFmpeg (si disponible sur l'hébergement) :
 *   - suppression des métadonnées, filigrane incrusté (logo), version légère 540p,
 *   - miniature, extrait de 5 s pour la vitrine (gros filigrane + fondu).
 * Sans FFmpeg (cas fréquent en mutualisé) :
 *   - le fichier est renommé aléatoirement, la miniature vient du navigateur (capture d'image),
 *   - le filigrane est un calque CSS sur le lecteur, l'extrait vitrine peut être déposé par l'admin.
 * Dans tous les cas : miniature FLOUTÉE générée côté serveur (GD), jamais un flou CSS.
 */
class VideoProcessor
{
    public function __construct(protected VideoStorage $storage) {}

    public function hasFfmpeg(): bool
    {
        return Cache::remember('ffmpeg_available', 3600, function () {
            if (! function_exists('proc_open')) {
                return false;
            }
            try {
                $p = new Process([config('platform.videos.ffmpeg_path'), '-version']);
                $p->setTimeout(10)->run();

                return $p->isSuccessful();
            } catch (\Throwable) {
                return false;
            }
        });
    }

    /**
     * @param  string  $sourcePath  fichier local complet (assemblé)
     * @param  string|null  $clientThumb  image JPEG en data-URL capturée par le navigateur
     */
    public function process(Video $video, string $sourcePath, ?string $clientThumb = null): void
    {
        @set_time_limit(0);
        $tmp = storage_path('app/private/tmp/'.Str::random(24));
        @mkdir($tmp, 0775, true);
        $folder = 'videos/'.substr(hash('sha256', $video->talent_profile_id.config('app.key')), 0, 16);
        $name = Str::random(32);
        $driver = $this->storage->for($video);
        $paths = [];

        try {
            if ($this->hasFfmpeg()) {
                $video->duration = $video->duration ?: $this->probeDuration($sourcePath);
                $logo = public_path('images/logo-white.png');

                // Vidéo complète : sans métadonnées + filigrane discret en bas à droite
                $this->ffmpeg(['-i', $sourcePath, '-i', $logo, '-filter_complex',
                    '[1]scale=iw*0.18:-1,format=rgba,colorchannelmixer=aa=0.55[wm];[0][wm]overlay=W-w-24:H-h-24',
                    '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart', "$tmp/full.mp4"]);
                // Version légère pour le défilement
                $this->ffmpeg(['-i', "$tmp/full.mp4", '-vf', 'scale=-2:960', '-map_metadata', '-1', '-c:v', 'libx264',
                    '-preset', 'veryfast', '-crf', '30', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', "$tmp/light.mp4"]);
                // Miniature
                $this->ffmpeg(['-ss', '1', '-i', "$tmp/full.mp4", '-frames:v', '1', '-vf', 'scale=-2:960', "$tmp/thumb.jpg"]);
                // Extrait vitrine 5 s : gros filigrane répété + fondu au noir (fichier séparé)
                if ($video->promo_consent) {
                    $sec = (int) config('platform.videos.teaser_seconds', 5);
                    $this->ffmpeg(['-ss', '1', '-t', (string) $sec, '-i', $sourcePath, '-i', $logo, '-filter_complex',
                        "[0]scale=-2:720[v];[1]scale=iw*0.5:-1,format=rgba,colorchannelmixer=aa=0.35[wm];[v][wm]overlay=(W-w)/2:(H-h)/2,fade=t=out:st=".($sec - 1).':d=1',
                        '-an', '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-movflags', '+faststart', "$tmp/teaser.mp4"]);
                }
            } else {
                copy($sourcePath, "$tmp/full.mp4");
                if ($clientThumb && ($img = $this->decodeImage($clientThumb))) {
                    imagejpeg($img, "$tmp/thumb.jpg", 82);
                    imagedestroy($img);
                }
            }

            if (is_file("$tmp/thumb.jpg")) {
                $this->blur("$tmp/thumb.jpg", "$tmp/blurred.jpg");
            }

            foreach (['full' => 'path', 'light' => 'light_path', 'teaser' => 'teaser_path'] as $file => $col) {
                if (is_file("$tmp/$file.mp4")) {
                    $driver->put("$tmp/$file.mp4", $paths[$col] = "$folder/{$name}_{$file}.mp4");
                }
            }
            foreach (['thumb' => 'thumbnail_path', 'blurred' => 'blurred_path'] as $file => $col) {
                if (is_file("$tmp/$file.jpg")) {
                    $driver->put("$tmp/$file.jpg", $paths[$col] = "$folder/{$name}_{$file}.jpg");
                }
            }

            $video->fill($paths);
            $video->size = filesize("$tmp/full.mp4") ?: $video->size;
            $video->status = Video::STATUS_PENDING; // → file de modération
            $video->save();
        } catch (\Throwable $e) {
            Log::error('Video processing failed', ['video' => $video->id, 'error' => $e->getMessage()]);
            $video->update(['status' => Video::STATUS_REJECTED, 'rejection_reason' => __('Le traitement de la vidéo a échoué. Réessayez avec un fichier MP4.')]);
            throw $e;
        } finally {
            @unlink($sourcePath);
            array_map('unlink', glob("$tmp/*") ?: []);
            @rmdir($tmp);
        }
    }

    /** Régénère un extrait vitrine (ex. quand l'admin ajoute une vidéo à la vitrine). */
    public function makeTeaserFromUpload(Video $video, string $uploadedFile): void
    {
        $folder = 'videos/'.substr(hash('sha256', $video->talent_profile_id.config('app.key')), 0, 16);
        $path = "$folder/".Str::random(32).'_teaser.mp4';
        $this->storage->for($video)->put($uploadedFile, $path);
        $video->update(['teaser_path' => $path]);
    }

    protected function ffmpeg(array $args): void
    {
        $p = new Process(array_merge([config('platform.videos.ffmpeg_path'), '-y', '-loglevel', 'error'], $args));
        $p->setTimeout(900)->mustRun();
    }

    protected function probeDuration(string $file): ?int
    {
        try {
            $p = new Process([config('platform.videos.ffprobe_path'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', $file]);
            $p->setTimeout(30)->run();

            return $p->isSuccessful() ? (int) round((float) trim($p->getOutput())) : null;
        } catch (\Throwable) {
            return null;
        }
    }

    protected function decodeImage(string $dataUrl): \GdImage|false
    {
        if (! preg_match('#^data:image/(jpeg|png|webp);base64,#', $dataUrl)) {
            return false;
        }
        $bin = base64_decode(substr($dataUrl, strpos($dataUrl, ',') + 1), true);
        if (! $bin || strlen($bin) > 3 * 1024 * 1024) {
            return false;
        }

        return @imagecreatefromstring($bin); // ré-encodé en JPEG : aucune métadonnée conservée
    }

    /**
     * Flou fort côté serveur : réduction à 24 px puis agrandissement + flou gaussien.
     * L'image d'origine est irrécupérable à partir du résultat.
     */
    public function blur(string $source, string $target): void
    {
        $img = @imagecreatefromstring((string) file_get_contents($source));
        if (! $img) {
            return;
        }
        $w = imagesx($img);
        $h = imagesy($img);
        $tw = 24;
        $th = max(1, (int) round($h * $tw / $w));
        $tiny = imagecreatetruecolor($tw, $th);
        imagecopyresampled($tiny, $img, 0, 0, 0, 0, $tw, $th, $w, $h);
        $outW = 360;
        $outH = (int) round($th * $outW / $tw);
        $out = imagecreatetruecolor($outW, $outH);
        imagecopyresampled($out, $tiny, 0, 0, 0, 0, $outW, $outH, $tw, $th);
        for ($i = 0; $i < 12; $i++) {
            imagefilter($out, IMG_FILTER_GAUSSIAN_BLUR);
        }
        imagefilter($out, IMG_FILTER_BRIGHTNESS, -15);
        imagejpeg($out, $target, 70);
        imagedestroy($img);
        imagedestroy($tiny);
        imagedestroy($out);
    }
}
