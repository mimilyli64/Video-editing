<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class AnalyticsEvent extends Model
{
    public const UPDATED_AT = null;

    protected $fillable = ['event', 'user_id', 'visitor', 'meta'];
    protected $casts = ['meta' => 'array'];

    public static function record(string $event, ?int $userId = null, array $meta = []): void
    {
        static::create([
            'event' => $event,
            'user_id' => $userId,
            'visitor' => request()?->session()?->getId() ? hash('sha256', request()->session()->getId()) : null,
            'meta' => $meta ?: null,
        ]);
    }
}
