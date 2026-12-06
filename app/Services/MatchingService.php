<?php

namespace App\Services;

use App\Models\Casting;
use App\Models\City;
use App\Models\TalentProfile;
use App\Support\Settings;
use Illuminate\Support\Collection;

/**
 * Score de compatibilité talent ↔ besoin (casting, brief, squad), en %.
 * Pondérations : config/platform.php (modifiables par l'admin via le réglage « matching_weights »).
 *
 * Critères acceptés : category_ids[], niche_ids[], language_id, city_id, region, country, budget, deadline (Carbon|null), remote_ok.
 */
class MatchingService
{
    public function weights(): array
    {
        return array_merge(config('platform.matching.weights'), (array) Settings::get('matching_weights', []));
    }

    /** @return array{score:int, reasons:array<int,string>} */
    public function score(TalentProfile $p, array $c): array
    {
        $w = $this->weights();
        $total = 0;
        $got = 0;
        $reasons = [];

        $add = function (string $key, float $ratio, ?string $reason = null) use (&$total, &$got, &$reasons, $w) {
            $total += $w[$key] ?? 0;
            $got += ($w[$key] ?? 0) * max(0, min(1, $ratio));
            if ($reason && $ratio >= 0.99) {
                $reasons[] = $reason;
            }
        };

        $catIds = array_filter((array) ($c['category_ids'] ?? []));
        if ($catIds) {
            $mine = $p->relationLoaded('categories') ? $p->categories->pluck('id')->all() : $p->categories()->pluck('categories.id')->all();
            $mine[] = $p->primary_category_id;
            $parentIds = $p->primaryCategory?->parent_id ? [$p->primaryCategory->parent_id] : [];
            $ratio = in_array($p->primary_category_id, $catIds) ? 1 : (array_intersect($catIds, array_merge($mine, $parentIds)) ? 0.7 : 0);
            $add('category', $ratio, __('Métier recherché'));
        }

        $nicheIds = array_filter((array) ($c['niche_ids'] ?? []));
        if ($nicheIds) {
            $mine = $p->relationLoaded('niches') ? $p->niches->pluck('id')->all() : $p->niches()->pluck('niches.id')->all();
            $add('niche', count(array_intersect($nicheIds, $mine)) / count($nicheIds), __('Expert de votre univers'));
        }

        if (! empty($c['language_id'])) {
            $mine = $p->relationLoaded('languages') ? $p->languages->pluck('id')->all() : $p->languages()->pluck('languages.id')->all();
            $add('language', in_array($c['language_id'], $mine) ? 1 : 0, __('Parle la langue'));
        }

        if (! empty($c['city_id']) || ! empty($c['region'])) {
            $region = $c['region'] ?? City::find($c['city_id'])?->region;
            $ratio = (! empty($c['city_id']) && $p->city_id == $c['city_id']) ? 1
                : (($region && $p->region === $region) ? 0.8
                : ($p->can_travel ? 0.6 : (($c['remote_ok'] ?? true) && $p->remote ? 0.5 : 0)));
            $add('location', $ratio, __('Proche de vous'));
        }

        if (! empty($c['budget'])) {
            $min = (float) $p->min_price;
            $budget = (float) $c['budget'];
            $ratio = ! $min ? 0.6 : ($min <= $budget ? 1 : max(0, 1 - ($min - $budget) / $budget));
            $add('budget', $ratio, __('Dans votre budget'));
        }

        $deadline = $c['deadline'] ?? null;
        $busy = $p->availability === 'busy'
            || ($deadline && $p->unavailabilities()->whereBetween('date', [now()->toDateString(), $deadline->toDateString()])->count() > max(2, now()->diffInDays($deadline) / 2));
        $add('availability', $busy ? 0.2 : 1, __('Disponible'));

        $add('rating', $p->rating_count ? (float) $p->rating_avg / 5 : 0.5, $p->rating_avg >= 4.5 ? __('Très bien noté') : null);
        $add('verified', $p->is_verified ? 1 : 0, __('Vérifié par l’agence'));

        return ['score' => $total ? (int) round($got / $total * 100) : 0, 'reasons' => array_slice($reasons, 0, 3)];
    }

    public function criteriaFromCasting(Casting $casting): array
    {
        return [
            'category_ids' => array_filter([$casting->category_id]),
            'niche_ids' => array_filter([$casting->niche_id]),
            'language_id' => $casting->language_id,
            'region' => $casting->city ? (City::where('name', $casting->city)->value('region') ?? null) : null,
            'budget' => $casting->budget_max ?: $casting->budget_min,
            'deadline' => $casting->deadline,
        ];
    }

    /** Castings ouverts les plus pertinents pour un talent. */
    public function castingsFor(TalentProfile $p, int $n = 10): Collection
    {
        $p->loadMissing(['categories', 'niches', 'languages', 'primaryCategory']);

        return Casting::open()->latest()->limit(200)->get()
            ->map(fn (Casting $c) => ['casting' => $c] + $this->score($p, $this->criteriaFromCasting($c)))
            ->sortByDesc(fn ($r) => [$r['casting']->isSponsoredNow() ? 1 : 0, $r['score']])
            ->take($n)->values();
    }

    /** Talents publiés classés pour un ensemble de critères. */
    public function talentsFor(array $criteria, int $n = 12, array $exclude = []): Collection
    {
        $q = TalentProfile::published()->with(['categories', 'niches', 'languages', 'primaryCategory'])->whereNotIn('id', $exclude);
        if ($cats = array_filter((array) ($criteria['category_ids'] ?? []))) {
            $q->where(fn ($w) => $w->whereIn('primary_category_id', $cats)
                ->orWhereHas('categories', fn ($h) => $h->whereIn('categories.id', $cats))
                ->orWhereHas('primaryCategory', fn ($h) => $h->whereIn('parent_id', $cats)));
        }

        return $q->limit(300)->get()
            ->map(fn (TalentProfile $p) => ['talent' => $p] + $this->score($p, $criteria))
            ->sortByDesc('score')->take($n)->values();
    }
}
