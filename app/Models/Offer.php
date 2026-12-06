<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

/** Offre « clé en main » vendue par l'agence. */
class Offer extends Model
{
    use HasTranslations;

    protected array $translatable = ['title', 'description', 'includes'];
    protected $fillable = ['slug', 'title', 'description', 'includes', 'price', 'currency', 'image_path', 'niche_id', 'is_active', 'sort'];
    protected $casts = ['is_active' => 'boolean', 'price' => 'decimal:2'];

    public function niche(): BelongsTo { return $this->belongsTo(Niche::class); }

    public function includeList(): array
    {
        $i = $this->includes ?? [];

        return $i[app()->getLocale()] ?? $i['fr'] ?? [];
    }

    public function getRouteKeyName(): string { return 'slug'; }
}
