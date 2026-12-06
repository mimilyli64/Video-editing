<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Support\Str;

class Squad extends Model
{
    protected $fillable = ['company_id', 'objective', 'niche_id', 'language_id', 'city_id', 'budget', 'estimated_total', 'status'];

    protected static function booted(): void
    {
        static::creating(fn (Squad $s) => $s->uuid ??= (string) Str::uuid());
    }

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }
    public function members(): HasMany { return $this->hasMany(SquadMember::class); }
}
