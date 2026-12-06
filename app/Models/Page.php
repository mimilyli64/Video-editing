<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;

class Page extends Model
{
    use HasTranslations;

    protected array $translatable = ['title', 'body'];
    protected $fillable = ['slug', 'title', 'body'];

    public function getRouteKeyName(): string { return 'slug'; }
}
