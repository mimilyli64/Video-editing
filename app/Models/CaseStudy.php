<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class CaseStudy extends Model
{
    use HasTranslations;

    protected array $translatable = ['title', 'headline', 'body'];
    protected $fillable = ['title', 'brand', 'niche_id', 'headline', 'body', 'metric_value', 'image_path', 'is_published', 'sort'];
    protected $casts = ['is_published' => 'boolean'];

    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }
}
