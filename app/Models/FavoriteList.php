<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;

class FavoriteList extends Model
{
    protected $fillable = ['name'];

    public function company(): BelongsTo { return $this->belongsTo(Company::class); }

    public function talents(): BelongsToMany
    {
        return $this->belongsToMany(TalentProfile::class, 'favorite_list_items')->withTimestamps();
    }
}
