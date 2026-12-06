<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\MorphTo;

/** Tentative détectée de partage de coordonnées (contournement de l'agence). */
class ContactAlert extends Model
{
    protected $fillable = ['user_id', 'source_type', 'source_id', 'field', 'excerpt', 'detected', 'status'];
    protected $casts = ['detected' => 'array'];

    public function user(): BelongsTo { return $this->belongsTo(User::class); }
    public function source(): MorphTo { return $this->morphTo(); }
}
