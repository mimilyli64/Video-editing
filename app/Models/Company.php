<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Company extends Model
{
    public const STATUS_PENDING = 'pending';
    public const STATUS_APPROVED = 'approved';
    public const STATUS_REJECTED = 'rejected';
    public const STATUS_SUSPENDED = 'suspended';

    protected $fillable = ['name', 'sector', 'website', 'socials', 'siret', 'phone', 'main_need', 'size',
        'logo_path', 'creator_types', 'usual_budget', 'onboarded'];

    protected $casts = [
        'creator_types' => 'array',
        'approved_at' => 'datetime',
        'callback_requested_at' => 'datetime',
        'onboarded' => 'boolean',
    ];

    public function user(): BelongsTo { return $this->belongsTo(User::class); }
    public function niches(): BelongsToMany { return $this->belongsToMany(Niche::class); }
    public function favoriteLists(): HasMany { return $this->hasMany(FavoriteList::class); }
    public function castings(): HasMany { return $this->hasMany(Casting::class); }
    public function briefs(): HasMany { return $this->hasMany(Brief::class)->latest(); }
    public function squads(): HasMany { return $this->hasMany(Squad::class)->latest(); }
    public function requests(): HasMany { return $this->hasMany(TalentRequest::class)->latest(); }
    public function missions(): HasMany { return $this->hasMany(Mission::class); }

    public function isApproved(): bool { return $this->status === self::STATUS_APPROVED; }
    public function isPending(): bool { return $this->status === self::STATUS_PENDING; }
}
