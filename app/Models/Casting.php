<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Support\Str;

class Casting extends Model
{
    protected $fillable = ['title', 'description', 'category_id', 'niche_id', 'budget_min', 'budget_max', 'currency',
        'deadline', 'city', 'language_id', 'criteria', 'status', 'is_sponsored', 'sponsored_until'];

    protected $casts = ['deadline' => 'date', 'is_sponsored' => 'boolean', 'sponsored_until' => 'datetime'];

    protected static function booted(): void
    {
        static::creating(fn (Casting $c) => $c->uuid ??= (string) Str::uuid());
    }

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function category(): BelongsTo { return $this->belongsTo(Category::class); }
    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }
    public function language(): BelongsTo { return $this->belongsTo(Language::class); }
    public function applications(): HasMany { return $this->hasMany(CastingApplication::class)->orderBy('position'); }

    public function scopeOpen($q)
    {
        return $q->where('status', 'open')->where(fn ($d) => $d->whereNull('deadline')->orWhereDate('deadline', '>=', now()));
    }

    public function isSponsoredNow(): bool
    {
        return $this->is_sponsored && (! $this->sponsored_until || $this->sponsored_until->isFuture());
    }

    public function publisherLabel(): string
    {
        // Règle n°1 (dans l'autre sens) : le talent ne voit jamais le nom de la marque,
        // seulement son secteur. Tout passe par l'agence.
        if (! $this->company) {
            return config('platform.agency_name');
        }

        return $this->company->sector ? __('Marque · :sector', ['sector' => $this->company->sector]) : __('Une marque partenaire');
    }

    public function getRouteKeyName(): string { return 'uuid'; }
}
