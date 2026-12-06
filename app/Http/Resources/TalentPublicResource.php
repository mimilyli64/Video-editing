<?php

namespace App\Http\Resources;

use App\Models\TalentProfile;
use App\Services\ContactFilter;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * ⚠️ RÈGLE N°1 — Seule représentation d'un talent autorisée pour une entreprise validée.
 *
 * LISTE BLANCHE : tout champ non listé ici n'est jamais envoyé au navigateur.
 * Jamais : nom de famille, e-mail, téléphone, adresse, site, pseudos, liens de réseaux, user_id.
 * Les textes libres repassent par le filtre anti-coordonnées (défense en profondeur).
 *
 * @mixin TalentProfile
 */
class TalentPublicResource extends JsonResource
{
    /** Clés d'attributs spécifiques autorisées (pas de texte libre non filtré). */
    public const SAFE_DETAILS = [
        'formats', 'raw_files', 'live_platforms', 'live_languages', 'sales_experience', 'equipment',
        'shoot_types', 'software', 'edit_formats', 'delivery_days', 'writing_types', 'writing_languages',
        'face_on_camera',
    ];

    public function toArray(Request $request): array
    {
        $filter = app(ContactFilter::class);
        $full = $this->additional['full'] ?? false;

        $data = [
            'uuid' => $this->uuid,
            'name' => $this->publicName(),
            'code' => $this->public_code,
            'category' => $this->primaryCategory?->t('name'),
            'category_slug' => $this->primaryCategory?->slug,
            'categories' => $this->whenLoaded('categories', fn () => $this->categories->map(fn ($c) => $c->t('name'))->values()->all(), []),
            'niches' => $this->niches->map(fn ($n) => ['slug' => $n->slug, 'name' => $n->t('name')])->values()->all(),
            'region' => $this->locationLabel(),
            'country' => $this->country,
            'from_price' => $this->min_price ? money($this->min_price, $this->currency) : null,
            'min_price' => $this->min_price ? (float) $this->min_price : null,
            'rating' => round((float) $this->rating_avg, 1),
            'rating_count' => (int) $this->rating_count,
            'verified' => (bool) $this->is_verified,
            'pro' => $this->isPro(),
            'tier' => $this->follower_tier,
            'followers' => $this->total_followers ? TalentProfile::roundFollowers((int) $this->total_followers) : null,
            'available_week' => $this->isAvailableThisWeek(),
            'cover' => ($v = $this->showreel ?? $this->approvedVideos->first()) ? [
                'uuid' => $v->uuid,
                'thumb' => route('media.thumb', $v->uuid),
                'play' => route('videos.play', $v->uuid),
            ] : null,
        ];

        if (! $full) {
            return $data;
        }

        return $data + [
            'bio' => $filter->clean($this->bio),
            'languages' => $this->languages->map(fn ($l) => $l->t('name'))->values()->all(),
            'can_travel' => (bool) $this->can_travel,
            'remote' => (bool) $this->remote,
            'years_experience' => (int) $this->years_experience,
            'apparent_age' => $this->apparent_age,
            'details' => collect($this->details ?? [])->only(self::SAFE_DETAILS)
                ->map(fn ($v) => is_string($v) ? $filter->clean($v) : $v)->all(),
            'engagement_rate' => $this->engagement_rate ? (float) $this->engagement_rate : null,
            'audience' => $this->audience,
            // Statistiques par réseau SANS pseudo ni lien
            'networks' => $this->socialAccounts->map(fn ($s) => [
                'network' => $s->network,
                'followers' => TalentProfile::roundFollowers((int) $s->followers),
                'verified' => (bool) $s->verified,
            ])->values()->all(),
            'availability' => $this->availability,
            'available_from' => $this->available_from?->toDateString(),
            'unavailable_days' => $this->unavailabilities->where('date', '>=', now()->startOfDay())->pluck('date')->map->toDateString()->values()->all(),
            'packs' => $this->packs->map(fn ($p) => [
                'id' => $p->id,
                'title' => $filter->clean($p->title),
                'description' => $filter->clean($p->description),
                'price' => money($p->price, $p->currency),
                'price_value' => (float) $p->price,
                'delivery_days' => $p->delivery_days,
                'revisions' => $p->revisions,
            ])->values()->all(),
            'videos' => $this->approvedVideos->map(fn ($v) => [
                'uuid' => $v->uuid,
                'kind' => $v->kind,
                'title' => $filter->clean($v->title),
                'niche' => $v->niche?->t('name'),
                'niche_slug' => $v->niche?->slug,
                'format' => $v->format,
                'duration' => $v->duration,
                'thumb' => route('media.thumb', $v->uuid),
                'play' => route('videos.play', $v->uuid),
            ])->values()->all(),
            'reviews' => $this->reviews->take(10)->map(fn ($r) => [
                'rating' => $r->rating,
                'comment' => $filter->clean($r->comment),
                'sector' => $r->company?->sector,
                'date' => $r->created_at->toDateString(),
            ])->values()->all(),
            'reliability' => (int) $this->reliability,
            'response_rate' => (int) $this->response_rate,
            'missions_completed' => (int) $this->missions_completed,
        ];
    }

    /** Relations nécessaires pour une fiche complète. */
    public static function fullRelations(): array
    {
        return ['primaryCategory', 'categories', 'niches', 'languages', 'city', 'socialAccounts', 'packs',
            'unavailabilities', 'approvedVideos.niche', 'showreel', 'reviews.company'];
    }

    public static function cardRelations(): array
    {
        return ['primaryCategory', 'niches', 'city', 'showreel', 'approvedVideos'];
    }
}
