<?php

namespace App\Models;

use Illuminate\Contracts\Auth\MustVerifyEmail;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Foundation\Auth\User as Authenticatable;
use Illuminate\Notifications\Notifiable;

class User extends Authenticatable implements MustVerifyEmail
{
    use HasFactory, Notifiable;

    public const ROLE_TALENT = 'talent';
    public const ROLE_COMPANY = 'entreprise';
    public const ROLE_ADMIN = 'admin';
    public const ROLE_MODERATOR = 'moderateur';

    protected $fillable = [
        'name', 'last_name', 'email', 'phone', 'password', 'role', 'status', 'locale',
        'last_login_at', 'terms_accepted_at',
    ];

    protected $hidden = ['password', 'remember_token'];

    protected function casts(): array
    {
        return [
            'email_verified_at' => 'datetime',
            'last_login_at' => 'datetime',
            'terms_accepted_at' => 'datetime',
            'password' => 'hashed',
        ];
    }

    public function talentProfile(): HasOne
    {
        return $this->hasOne(TalentProfile::class);
    }

    public function company(): HasOne
    {
        return $this->hasOne(Company::class);
    }

    public function subscriptions(): HasMany
    {
        return $this->hasMany(Subscription::class);
    }

    public function activeSubscription(): HasOne
    {
        return $this->hasOne(Subscription::class)->where('status', 'active')
            ->where(fn ($q) => $q->whereNull('ends_at')->orWhere('ends_at', '>', now()))->latestOfMany();
    }

    public function isTalent(): bool { return $this->role === self::ROLE_TALENT; }
    public function isCompany(): bool { return $this->role === self::ROLE_COMPANY; }
    public function isAdmin(): bool { return $this->role === self::ROLE_ADMIN; }
    public function isModerator(): bool { return $this->role === self::ROLE_MODERATOR; }

    /** Admin ou modérateur : accès au back-office. */
    public function isStaff(): bool
    {
        return in_array($this->role, [self::ROLE_ADMIN, self::ROLE_MODERATOR], true);
    }

    public function isSuspended(): bool
    {
        return $this->status === 'suspended';
    }

    /** Entreprise validée par l'agence : seule condition pour voir les talents. */
    public function isApprovedCompany(): bool
    {
        return $this->isCompany() && ! $this->isSuspended() && $this->company?->status === Company::STATUS_APPROVED;
    }

    /** Peut voir le contenu talent protégé (vidéos complètes, profils). */
    public function canViewTalents(): bool
    {
        return $this->isStaff() || $this->isApprovedCompany();
    }

    public function fullName(): string
    {
        return trim($this->name.' '.$this->last_name);
    }

    public function dashboardRoute(): string
    {
        return match ($this->role) {
            self::ROLE_ADMIN, self::ROLE_MODERATOR => route('admin.dashboard'),
            self::ROLE_TALENT => route('talent.dashboard'),
            default => route('company.home'),
        };
    }
}
