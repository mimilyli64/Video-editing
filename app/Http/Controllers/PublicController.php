<?php

namespace App\Http\Controllers;

use App\Models\Category;
use App\Models\Page;
use App\Models\TalentProfile;
use App\Services\ShowcaseService;

/** Pages marketing publiques (indexées). Aucune donnée identifiante de talent. */
class PublicController extends Controller
{
    public function category(Category $category, ShowcaseService $showcase)
    {
        abort_unless($category->is_active, 404);
        $filters = ['category' => $category->slug];
        $prices = collect($showcase->priceRanges())->firstWhere('slug', $category->parent?->slug ?? $category->slug);

        return view('public.category', [
            'category' => $category,
            'count' => $showcase->count($filters),
            'verified' => $showcase->filteredQuery($filters)->where('is_verified', true)->count(),
            'teasers' => $showcase->teasers($filters, 8),
            'prices' => $prices,
            'byNiche' => collect($showcase->counters()['niches'])->map(fn ($n) => $n + ['count' => $showcase->count($filters + ['niche' => $n['slug']])])
                ->filter(fn ($n) => $n['count'] > 0)->sortByDesc('count')->take(12)->values(),
        ]);
    }

    public function page(string $slug)
    {
        $page = Page::where('slug', $slug)->firstOrFail();

        return view('public.page', compact('page'));
    }
}
