<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;

class Language extends Model
{
    use HasTranslations;

    protected array $translatable = ['name'];
    protected $fillable = ['code', 'name', 'sort'];
}
