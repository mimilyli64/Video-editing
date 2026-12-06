<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class CastingApplication extends Model
{
    public const STATUSES = ['received', 'shortlisted', 'selected', 'rejected'];

    protected $fillable = ['talent_profile_id', 'message', 'video_id', 'status', 'position'];

    public function casting(): BelongsTo { return $this->belongsTo(Casting::class); }
    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
    public function video(): BelongsTo { return $this->belongsTo(Video::class); }
}
