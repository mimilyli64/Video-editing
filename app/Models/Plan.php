<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;

class Plan extends Model
{
    use HasTranslations;

    protected array $translatable = ['name', 'features'];

    protected $fillable = ['slug', 'audience', 'name', 'features', 'price', 'currency', 'interval', 'quotas', 'stripe_price_id', 'is_active', 'sort'];
    protected $casts = ['quotas' => 'array', 'is_active' => 'boolean', 'price' => 'decimal:2'];

    public function quota(string $key, $default = null) { return data_get($this->quotas, $key, $default); }

    /** Liste des avantages dans la langue courante. */
    public function featureList(): array
    {
        $f = $this->features ?? [];

        return $f[app()->getLocale()] ?? $f['fr'] ?? [];
    }
}
