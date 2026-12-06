<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Builder;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Support\Str;

/**
 * Profil talent.
 *
 * ⚠️ Règle n°1 : ne jamais sérialiser ce modèle tel quel vers une entreprise.
 * Passer TOUJOURS par App\Http\Resources\TalentPublicResource (ou ->publicName()).
 * $hidden ci-dessous est une ceinture de sécurité supplémentaire.
 */
class TalentProfile extends Model
{
    public const STATUS_DRAFT = 'draft';
    public const STATUS_PENDING = 'pending';
    public const STATUS_CHANGES = 'changes_requested';
    public const STATUS_PUBLISHED = 'published';
    public const STATUS_SUSPENDED = 'suspended';

    public const TIERS = ['nano' => 0, 'micro' => 10_000, 'macro' => 100_000, 'mega' => 1_000_000];

    protected $guarded = ['id', 'user_id', 'uuid', 'public_code', 'is_verified', 'is_featured', 'status'];

    /** Champs privés jamais sérialisés automatiquement. */
    protected $hidden = ['user_id', 'address', 'website', 'admin_message', 'user', 'socialAccounts'];

    protected $casts = [
        'details' => 'array',
        'audience' => 'array',
        'can_travel' => 'boolean',
        'remote' => 'boolean',
        'show_first_name' => 'boolean',
        'is_verified' => 'boolean',
        'is_featured' => 'boolean',
        'showcase_consent' => 'boolean',
        'available_from' => 'date',
        'verified_at' => 'datetime',
        'pro_until' => 'datetime',
        'boost_until' => 'datetime',
        'published_at' => 'datetime',
        'min_price' => 'decimal:2',
        'rating_avg' => 'decimal:2',
        'engagement_rate' => 'decimal:2',
    ];

    protected static function booted(): void
    {
        static::creating(function (TalentProfile $p) {
            $p->uuid ??= (string) Str::uuid();
            $p->public_code ??= static::generateCode();
        });
    }

    /** Code public unique type « A127 ». */
    public static function generateCode(): string
    {
        do {
            $code = chr(random_int(65, 90)).random_int(100, 999);
        } while (static::where('public_code', $code)->exists());

        return $code;
    }

    // ── Relations ─────────────────────────────────────────────
    public function user(): BelongsTo { return $this->belongsTo(User::class); }
    public function primaryCategory(): BelongsTo { return $this->belongsTo(Category::class, 'primary_category_id'); }
    public function categories(): BelongsToMany { return $this->belongsToMany(Category::class); }
    public function niches(): BelongsToMany { return $this->belongsToMany(Niche::class); }
    public function languages(): BelongsToMany { return $this->belongsToMany(Language::class); }
    public function city(): BelongsTo { return $this->belongsTo(City::class); }
    public function socialAccounts(): HasMany { return $this->hasMany(SocialAccount::class); }
    public function packs(): HasMany { return $this->hasMany(Pack::class)->orderBy('sort')->orderBy('price'); }
    public function unavailabilities(): HasMany { return $this->hasMany(Unavailability::class); }
    public function videos(): HasMany { return $this->hasMany(Video::class)->orderBy('sort'); }
    public function approvedVideos(): HasMany { return $this->videos()->where('status', Video::STATUS_APPROVED)->where('kind', '!=', 'casting'); }
    public function showreel(): HasOne { return $this->hasOne(Video::class)->where('kind', 'showreel')->where('status', Video::STATUS_APPROVED)->latestOfMany(); }
    public function reviews(): HasMany { return $this->hasMany(Review::class)->where('status', 'published')->latest(); }
    public function applications(): HasMany { return $this->hasMany(CastingApplication::class); }
    public function missions(): HasMany { return $this->hasMany(Mission::class); }

    // ── Scopes ────────────────────────────────────────────────
    public function scopePublished(Builder $q): Builder
    {
        return $q->where('status', self::STATUS_PUBLISHED)
            ->whereHas('user', fn ($u) => $u->where('status', 'active'));
    }

    public function scopeAvailableThisWeek(Builder $q): Builder
    {
        return $q->where(fn ($w) => $w->where('availability', 'available')
            ->orWhere(fn ($f) => $f->where('availability', 'from')->whereDate('available_from', '<=', now()->endOfWeek())));
    }

    /** Ordre de mise en avant : boost actif, Pro, vérifié, complétion, note. */
    public function scopeRanked(Builder $q): Builder
    {
        return $q->orderByRaw('CASE WHEN boost_until > ? THEN 1 ELSE 0 END DESC', [now()])
            ->orderByRaw('CASE WHEN pro_until > ? THEN 1 ELSE 0 END DESC', [now()])
            ->orderByDesc('is_verified')->orderByDesc('completion')->orderByDesc('rating_avg');
    }

    // ── Affichage anonymisé ───────────────────────────────────
    /**
     * Nom affiché aux entreprises : « Créatrice UGC #A127 », ou prénom si l'admin l'autorise.
     * Jamais le nom de famille.
     */
    public function publicName(): string
    {
        $label = $this->primaryCategory?->t('name') ?? __('Talent');
        if ($this->show_first_name && $this->user) {
            return Str::of($this->user->name)->before(' ')->limit(20, '').' · '.$label;
        }

        return $label.' #'.$this->public_code;
    }

    public function locationLabel(): string
    {
        return $this->region ?: ($this->city?->region ?? $this->city?->name ?? '');
    }

    public static function tierFor(int $followers): ?string
    {
        if ($followers <= 0) {
            return null;
        }
        $tier = 'nano';
        foreach (self::TIERS as $name => $min) {
            if ($followers >= $min) {
                $tier = $name;
            }
        }

        return $tier;
    }

    /** « 45k+ », « 1.2M+ » : arrondi volontaire. */
    public static function roundFollowers(int $n): string
    {
        if ($n >= 1_000_000) {
            return rtrim(rtrim(number_format(floor($n / 100_000) / 10, 1, '.', ''), '0'), '.').'M+';
        }
        if ($n >= 1_000) {
            return (string) (floor($n / 1000)).'k+';
        }

        return (string) $n;
    }

    public function isBoosted(): bool { return $this->boost_until?->isFuture() ?? false; }
    public function isPro(): bool { return $this->pro_until?->isFuture() ?? false; }

    public function isAvailableThisWeek(): bool
    {
        return $this->availability === 'available'
            || ($this->availability === 'from' && $this->available_from?->lte(now()->endOfWeek()));
    }

    public function attr(string $key, $default = null)
    {
        return data_get($this->details, $key, $default);
    }

    public function getRouteKeyName(): string { return 'uuid'; }
}
