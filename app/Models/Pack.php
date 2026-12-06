<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Pack extends Model
{
    protected $fillable = ['title', 'description', 'price', 'currency', 'delivery_days', 'revisions', 'sort'];
    protected $casts = ['price' => 'decimal:2'];

    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
}
