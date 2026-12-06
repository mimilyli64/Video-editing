<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;

/** Niche = Univers immersif avec sa propre identité visuelle. */
class Niche extends Model
{
    use HasTranslations;

    protected array $translatable = ['name', 'tagline'];

    protected $fillable = ['slug', 'name', 'tagline', 'icon', 'color_primary', 'color_secondary', 'color_accent',
        'ambiance', 'video_path', 'poster_path', 'best_formats', 'is_universe', 'is_visible', 'sort'];

    protected $casts = ['best_formats' => 'array', 'is_universe' => 'boolean', 'is_visible' => 'boolean'];

    public function talents(): BelongsToMany
    {
        return $this->belongsToMany(TalentProfile::class);
    }

    public function scopeVisible($q) { return $q->where('is_visible', true)->orderBy('sort'); }

    public function getRouteKeyName(): string { return 'slug'; }

    /** Variables CSS appliquées à toute l'interface quand on entre dans l'univers. */
    public function cssVars(): string
    {
        return "--u1: {$this->color_primary}; --u2: {$this->color_secondary}; --u3: {$this->color_accent};";
    }
}
