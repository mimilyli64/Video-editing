<?php

namespace App\Services;

use App\Http\Resources\TalentTeaserResource;
use App\Models\Category;
use App\Models\Niche;
use App\Models\Pack;
use App\Models\TalentProfile;
use App\Models\Video;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;

/**
 * Vitrine d'attraction : vrais chiffres, cartes floutées, extraits « Best of »,
 * fourchettes de prix réelles. Rien qui permette d'identifier un talent.
 */
class ShowcaseService
{
    /** Compteurs en direct (cache 10 min). */
    public function counters(): array
    {
        return Cache::remember('showcase.counters.'.app()->getLocale(), 600, function () {
            $published = TalentProfile::published();

            return [
                'total' => (clone $published)->count(),
                'verified' => (clone $published)->where('is_verified', true)->count(),
                'categories' => Category::active()->roots()->withCount(['primaryTalents as talents_count' => fn ($q) => $q->published()])
                    ->get()->map(fn ($c) => ['slug' => $c->slug, 'name' => $c->t('name'), 'icon' => $c->icon, 'count' => $c->talents_count])->all(),
                'niches' => Niche::visible()->withCount(['talents as talents_count' => fn ($q) => $q->published()])
                    ->get()->map(fn ($n) => ['slug' => $n->slug, 'name' => $n->t('name'), 'count' => $n->talents_count])->all(),
                'videos' => Video::approved()->count(),
            ];
        });
    }

    /** Cartes floutées (teasers) correspondant à des critères. */
    public function teasers(array $filters = [], int $limit = 12): array
    {
        $query = $this->filteredQuery($filters)->with(['primaryCategory', 'niches', 'city', 'showreel', 'approvedVideos'])
            ->ranked()->limit($limit);

        return TalentTeaserResource::collection($query->get())->resolve();
    }

    public function count(array $filters = []): int
    {
        return $this->filteredQuery($filters)->count();
    }

    /** Requête commune au simulateur ouvert à tous. */
    public function filteredQuery(array $filters)
    {
        return TalentProfile::published()
            ->when($filters['category'] ?? null, fn ($q, $slug) => $q->where(fn ($w) => $w
                ->whereHas('primaryCategory', fn ($c) => $c->where('slug', $slug)->orWhereHas('parent', fn ($p) => $p->where('slug', $slug)))
                ->orWhereHas('categories', fn ($c) => $c->where('slug', $slug))))
            ->when($filters['niche'] ?? null, fn ($q, $slug) => $q->whereHas('niches', fn ($n) => $n->where('slug', $slug)))
            ->when($filters['language'] ?? null, fn ($q, $code) => $q->whereHas('languages', fn ($l) => $l->where('code', $code)))
            ->when($filters['budget'] ?? null, fn ($q, $b) => $q->where('min_price', '<=', (float) $b))
            ->when($filters['region'] ?? null, fn ($q, $r) => $q->where('region', $r));
    }

    /** Fourchettes de prix réelles par catégorie, calculées à partir des packs. */
    public function priceRanges(): array
    {
        return Cache::remember('showcase.prices.'.app()->getLocale(), 600, function () {
            $rows = Pack::query()
                ->join('talent_profiles', 'talent_profiles.id', '=', 'packs.talent_profile_id')
                ->where('talent_profiles.status', TalentProfile::STATUS_PUBLISHED)
                ->groupBy('talent_profiles.primary_category_id')
                ->select('talent_profiles.primary_category_id', DB::raw('MIN(packs.price) as min_price'), DB::raw('MAX(packs.price) as max_price'), DB::raw('AVG(packs.price) as avg_price'))
                ->get()->keyBy('primary_category_id');

            return Category::active()->roots()->get()->map(function ($c) use ($rows) {
                $ids = collect([$c->id])->merge($c->children->pluck('id'));
                $r = $rows->only($ids->all());
                if ($r->isEmpty()) {
                    return null;
                }

                return [
                    'slug' => $c->slug, 'name' => $c->t('name'), 'icon' => $c->icon,
                    'min' => money($r->min('min_price')), 'max' => money($r->max('max_price')),
                    'avg' => money(round($r->avg('avg_price'))),
                    'examples' => Pack::whereIn('talent_profile_id', TalentProfile::published()->whereIn('primary_category_id', $ids)->select('id'))
                        ->inRandomOrder()->limit(3)->get()->map(fn ($p) => ['title' => app(ContactFilter::class)->clean($p->title), 'price' => money($p->price, $p->currency)])->all(),
                ];
            })->filter()->values()->all();
        });
    }

    /**
     * Vidéos « Best of » choisies par l'admin, avec accord écrit du talent.
     * On ne renvoie QUE l'URL de l'extrait de 5 s (fichier séparé, filigrané) et le poster flouté.
     */
    public function bestOf(int $limit = 12): array
    {
        return Video::approved()->where('in_showcase', true)->where('promo_consent', true)
            ->whereNotNull('teaser_path')
            ->whereHas('talentProfile', fn ($q) => $q->published()->where('showcase_consent', true))
            ->with(['talentProfile.primaryCategory', 'niche'])
            ->inRandomOrder()->limit($limit)->get()
            ->map(fn (Video $v) => [
                'teaser' => route('media.teaser', $v->uuid),
                'poster' => $v->blurred_path ? route('media.blurred', $v->uuid) : null,
                'category' => $v->talentProfile->primaryCategory?->t('name'),
                'niche' => $v->niche?->t('name'),
            ])->all();
    }
}
