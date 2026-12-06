<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;
use Illuminate\Database\Eloquent\Relations\HasMany;

/** Demande d'entreprise traitée par l'agence (CRM). */
class TalentRequest extends Model
{
    public const TYPES = ['talent', 'assisted', 'squad', 'offer', 'callback'];
    public const STATUSES = ['new', 'in_progress', 'selection_sent', 'done', 'cancelled'];

    protected $fillable = ['company_id', 'type', 'talent_profile_id', 'squad_id', 'brief_id', 'offer_id', 'message', 'budget',
        'status', 'admin_notes', 'assigned_to'];

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
    public function squad(): BelongsTo { return $this->belongsTo(Squad::class); }
    public function brief(): BelongsTo { return $this->belongsTo(Brief::class); }
    public function offer(): BelongsTo { return $this->belongsTo(Offer::class); }
    public function assignee(): BelongsTo { return $this->belongsTo(User::class, 'assigned_to'); }
    public function activities(): HasMany { return $this->hasMany(RequestActivity::class)->latest(); }

    public function proposals(): BelongsToMany
    {
        return $this->belongsToMany(TalentProfile::class, 'request_proposals')->withPivot('note')->withTimestamps();
    }
}
