<?php

namespace App\Services;

use App\Models\TalentProfile;
use Illuminate\Database\Eloquent\Builder;

/**
 * Recherche avancée des talents publiés (entreprises validées et staff uniquement).
 * Tous les filtres sont optionnels ; les colonnes filtrées sont indexées en base.
 */
class TalentSearch
{
    public const SORTS = ['relevance', 'rating', 'price_asc', 'price_desc', 'newest'];

    public function query(array $f): Builder
    {
        $q = TalentProfile::published();

        if ($cat = $f['category'] ?? null) {
            $q->where(fn ($w) => $w
                ->whereHas('primaryCategory', fn ($c) => $c->where('slug', $cat)->orWhereHas('parent', fn ($p) => $p->where('slug', $cat)))
                ->orWhereHas('categories', fn ($c) => $c->where('slug', $cat)));
        }
        if ($niches = array_filter((array) ($f['niches'] ?? []))) {
            $q->whereHas('niches', fn ($n) => $n->whereIn('slug', $niches));
        }
        if ($langs = array_filter((array) ($f['languages'] ?? []))) {
            foreach ($langs as $code) {
                $q->whereHas('languages', fn ($l) => $l->where('code', $code));
            }
        }
        $q->when($f['country'] ?? null, fn ($w, $v) => $w->where('country', $v))
          ->when($f['region'] ?? null, fn ($w, $v) => $w->where('region', $v))
          ->when($f['city'] ?? null, fn ($w, $v) => $w->where('city_id', $v))
          ->when(! empty($f['travel']), fn ($w) => $w->where('can_travel', true))
          ->when(! empty($f['remote']), fn ($w) => $w->where('remote', true))
          ->when(! empty($f['verified']), fn ($w) => $w->where('is_verified', true))
          ->when(! empty($f['available_week']), fn ($w) => $w->availableThisWeek())
          ->when(($f['price_min'] ?? '') !== '' && $f['price_min'] !== null, fn ($w) => $w->where('min_price', '>=', (float) $f['price_min']))
          ->when(($f['price_max'] ?? '') !== '' && $f['price_max'] !== null, fn ($w) => $w->where('min_price', '<=', (float) $f['price_max']))
          ->when($f['experience'] ?? null, fn ($w, $v) => $w->where('years_experience', '>=', (int) $v))
          ->when($f['rating'] ?? null, fn ($w, $v) => $w->where('rating_avg', '>=', (float) $v))
          ->when($f['tier'] ?? null, fn ($w, $v) => $w->where('follower_tier', $v));

        // Attributs spécifiques (formats, logiciels, matériel…) stockés en JSON
        foreach ((array) ($f['details'] ?? []) as $key => $values) {
            if (! preg_match('/^[a-z_]+$/', (string) $key)) {
                continue;
            }
            foreach (array_filter((array) $values) as $val) {
                $q->whereJsonContains("details->$key", $val);
            }
        }

        if ($term = trim((string) ($f['q'] ?? ''))) {
            // Recherche libre sur des champs NON identifiants uniquement
            $q->where(fn ($w) => $w->where('bio', 'like', "%$term%")->orWhere('public_code', $term)
                ->orWhereHas('packs', fn ($p) => $p->where('title', 'like', "%$term%")));
        }

        return match ($f['sort'] ?? 'relevance') {
            'rating' => $q->orderByDesc('rating_avg')->orderByDesc('rating_count'),
            'price_asc' => $q->orderByRaw('min_price IS NULL')->orderBy('min_price'),
            'price_desc' => $q->orderByDesc('min_price'),
            'newest' => $q->orderByDesc('published_at'),
            default => $q->ranked(),
        };
    }
}
