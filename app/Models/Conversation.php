<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;

class Conversation extends Model
{
    protected $fillable = ['subject', 'type', 'company_id', 'talent_profile_id', 'is_blocked', 'last_message_at'];
    protected $casts = ['is_blocked' => 'boolean', 'last_message_at' => 'datetime'];

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
    public function messages(): HasMany { return $this->hasMany(Message::class); }
    public function lastMessage(): HasOne { return $this->hasOne(Message::class)->latestOfMany(); }

    public function participants(): BelongsToMany
    {
        return $this->belongsToMany(User::class, 'conversation_participants')->withPivot('last_read_at');
    }

    public function scopeFor($q, User $user)
    {
        return $q->whereHas('participants', fn ($p) => $p->where('users.id', $user->id));
    }
}
