<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Invoice extends Model
{
    protected $fillable = ['number', 'type', 'user_id', 'mission_id', 'order_id', 'customer', 'items', 'subtotal', 'tax_rate',
        'tax', 'total', 'currency', 'status', 'issued_on', 'due_on', 'paid_at'];
    protected $casts = ['customer' => 'array', 'items' => 'array', 'issued_on' => 'date', 'due_on' => 'date', 'paid_at' => 'datetime'];

    public function user(): BelongsTo { return $this->belongsTo(User::class); }
    public function mission(): BelongsTo { return $this->belongsTo(Mission::class); }
    public function order(): BelongsTo { return $this->belongsTo(Order::class); }
}
