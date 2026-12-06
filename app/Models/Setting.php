<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/** Paramètres modifiables depuis le back-office. Utiliser App\Support\Settings pour lire/écrire. */
class Setting extends Model
{
    protected $fillable = ['key', 'value'];
    protected $casts = ['value' => 'json'];
}
