<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class RequestActivity extends Model
{
    protected $fillable = ['user_id', 'type', 'body'];

    public function user(): BelongsTo { return $this->belongsTo(User::class); }
}
