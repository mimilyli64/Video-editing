<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class SquadMember extends Model
{
    protected $fillable = ['role', 'talent_profile_id', 'pack_id'];

    public function squad(): BelongsTo { return $this->belongsTo(Squad::class); }
    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
    public function pack(): BelongsTo { return $this->belongsTo(Pack::class); }
}
