<?php

namespace App\Models;

use App\Models\Concerns\HasTranslations;
use Illuminate\Database\Eloquent\Model;

class Testimonial extends Model
{
    use HasTranslations;

    protected array $translatable = ['quote'];
    protected $fillable = ['author', 'role', 'company', 'quote', 'logo_path', 'is_published', 'sort'];
    protected $casts = ['is_published' => 'boolean'];
}
