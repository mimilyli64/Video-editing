<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Review extends Model
{
    protected $fillable = ['mission_id', 'company_id', 'talent_profile_id', 'rating', 'comment', 'status'];

    public function mission(): BelongsTo { return $this->belongsTo(Mission::class); }
    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function talentProfile(): BelongsTo { return $this->belongsTo(TalentProfile::class); }
}
