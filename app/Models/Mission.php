<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Support\Str;

/** Mission enregistrée par l'agence : seule une mission terminée permet de laisser un avis. */
class Mission extends Model
{
    public const STATUSES = ['planned', 'in_progress', 'completed', 'cancelled'];

    protected $fillable = ['company_id', 'talent_profile_id', 'talent_request_id', 'niche_id', 'category_id', 'title',
        'client_amount', 'talent_amount', 'margin', 'commission_rate', 'currency', 'status', 'starts_on', 'completed_at'];

    protected $casts = ['client_amount' => 'decimal:2', 'talent_amount' => 'decimal:2', 'margin' => 'decimal:2',
        'commission_rate' => 'decimal:2', 'starts_on' => 'date', 'completed_at' => 'datetime'];

    protected static function booted(): void
    {
        static::creating(fn (Mission $m) => $m->uuid ??= (string) Str::uuid());
        // La marge est toujours recalculée automatiquement.
        static::saving(function (Mission $m) {
            $m->margin = round((float) $m->client_amount - (float) $m->talent_amount, 2);
            $m->commission_rate = (float) $m->client_amount > 0 ? round($m->margin / (float) $m->client_amount * 100, 2) : 0;
        });
    }

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }
    public function category(): BelongsTo { return $this->belongsTo(Category::class); }
    public function review(): HasOne { return $this->hasOne(Review::class); }
}
