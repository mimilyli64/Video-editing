<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Category extends Model
{
    use HasTranslations;

    protected array $translatable = ['name', 'description'];

    protected $fillable = ['parent_id', 'slug', 'name', 'description', 'icon', 'attribute_group', 'squad_role', 'sort', 'is_active'];

    protected $casts = ['is_active' => 'boolean'];

    public function parent(): BelongsTo { return $this->belongsTo(Category::class, 'parent_id'); }
    public function children(): HasMany { return $this->hasMany(Category::class, 'parent_id')->orderBy('sort'); }

    public function primaryTalents(): HasMany
    {
        return $this->hasMany(TalentProfile::class, 'primary_category_id');
    }

    public function talents(): BelongsToMany
    {
        return $this->belongsToMany(TalentProfile::class);
    }

    public function scopeActive($q) { return $q->where('is_active', true)->orderBy('sort'); }
    public function scopeRoots($q) { return $q->whereNull('parent_id'); }

    public function getRouteKeyName(): string { return 'slug'; }
}
