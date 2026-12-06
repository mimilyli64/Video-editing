<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Brief extends Model
{
    protected $fillable = ['company_id', 'objective', 'product', 'niche_id', 'categories', 'platforms', 'videos_count', 'tone',
        'budget', 'deadline', 'city_id', 'language_id', 'shortlist', 'ai_suggestions'];

    protected $casts = ['categories' => 'array', 'platforms' => 'array', 'shortlist' => 'array', 'deadline' => 'date'];

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }
    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }
    public function city(): BelongsTo { return $this->belongsTo(City::class); }
    public function language(): BelongsTo { return $this->belongsTo(Language::class); }
}
