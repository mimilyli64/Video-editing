<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Database\Eloquent\Relations\MorphTo;
use Illuminate\Support\Str;

class Order extends Model
{
    protected $fillable = ['user_id', 'type', 'orderable_type', 'orderable_id', 'label', 'amount', 'currency', 'status',
        'payment_method', 'stripe_session_id', 'paid_at'];
    protected $casts = ['paid_at' => 'datetime', 'amount' => 'decimal:2'];

    protected static function booted(): void
    {
        static::creating(fn (Order $o) => $o->uuid ??= (string) Str::uuid());
    }

    public function user(): BelongsTo { return $this->belongsTo(User::class); }
    public function orderable(): MorphTo { return $this->morphTo(); }
    public function invoice(): HasOne { return $this->hasOne(Invoice::class); }
}
