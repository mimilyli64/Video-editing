<?php

namespace App\Http\Resources;

use App\Models\TalentProfile;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * Carte talent FLOUTÉE pour visiteurs et entreprises non validées (vitrine d'attraction).
 * Ne contient AUCUN identifiant de profil, aucun nom, aucune vidéo complète :
 * catégorie, niches, région, palier, note, prix « à partir de », miniature floutée côté serveur.
 *
 * @mixin TalentProfile
 */
class TalentTeaserResource extends JsonResource
{
    public function toArray(Request $request): array
    {
        $video = $this->relationLoaded('showreel') ? ($this->showreel ?? $this->approvedVideos->first()) : null;

        return [
            'category' => $this->primaryCategory?->t('name'),
            'category_icon' => $this->primaryCategory?->icon,
            'niches' => $this->niches->take(3)->map(fn ($n) => $n->t('name'))->values()->all(),
            'region' => $this->locationLabel(),
            'tier' => $this->follower_tier ? __('tier.'.$this->follower_tier) : null,
            'followers' => $this->total_followers ? TalentProfile::roundFollowers((int) $this->total_followers) : null,
            'rating' => $this->rating_count ? round((float) $this->rating_avg, 1) : null,
            'rating_count' => (int) $this->rating_count,
            'from_price' => $this->min_price ? money($this->min_price, $this->currency) : null,
            'verified' => (bool) $this->is_verified,
            'blurred' => $video?->blurred_path ? route('media.blurred', $video->uuid) : null,
        ];
    }
}
