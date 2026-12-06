<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Boost extends Model
{
    protected $fillable = ['talent_profile_id', 'niche_id', 'order_id', 'starts_at', 'ends_at'];
    protected $casts = ['starts_at' => 'datetime', 'ends_at' => 'datetime'];

    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
}
