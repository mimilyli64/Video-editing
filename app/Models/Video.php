<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Support\Str;

/**
 * Vidéo hébergée sur la plateforme. Les chemins de fichiers ne sont JAMAIS envoyés
 * au navigateur : la lecture passe par App\Services\Video\VideoStorage::signedUrl().
 */
class Video extends Model
{
    public const STATUS_PROCESSING = 'processing';
    public const STATUS_PENDING = 'pending';
    public const STATUS_APPROVED = 'approved';
    public const STATUS_REJECTED = 'rejected';

    public const FORMATS = ['unboxing', 'temoignage', 'tutoriel', 'avant_apres', 'voix_off', 'hook', 'face_camera', 'sans_visage', 'live', 'pub', 'corporate', 'evenementiel', 'clip', 'motion', 'autre'];

    protected $fillable = ['kind', 'title', 'niche_id', 'format', 'disk', 'path', 'light_path', 'thumbnail_path',
        'blurred_path', 'teaser_path', 'external_id', 'duration', 'size', 'status', 'rejection_reason',
        'promo_consent', 'in_showcase', 'sort'];

    protected $hidden = ['path', 'light_path', 'thumbnail_path', 'teaser_path', 'external_id', 'disk', 'talent_profile_id'];

    protected $casts = ['promo_consent' => 'boolean', 'in_showcase' => 'boolean'];

    protected static function booted(): void
    {
        static::creating(fn (Video $v) => $v->uuid ??= (string) Str::uuid());
    }

    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }

    public function scopeApproved($q) { return $q->where('status', self::STATUS_APPROVED); }

    public function getRouteKeyName(): string { return 'uuid'; }
}
