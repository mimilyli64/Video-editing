<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

/** Comptes réseaux d'un talent : pseudo et lien visibles uniquement par l'admin. */
class SocialAccount extends Model
{
    public const NETWORKS = ['instagram', 'tiktok', 'youtube', 'snapchat', 'linkedin', 'facebook'];

    protected $fillable = ['network', 'handle', 'url', 'followers', 'verified'];
    protected $hidden = ['handle', 'url'];
    protected $casts = ['verified' => 'boolean'];

    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
}
