<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

/** Session d'upload fractionné (reprise possible après coupure). */
class VideoUpload extends Model
{
    protected $fillable = ['uuid', 'user_id', 'original_name', 'total_size', 'received', 'meta', 'status'];
    protected $casts = ['meta' => 'array'];

    public function getRouteKeyName(): string { return 'uuid'; }
}
