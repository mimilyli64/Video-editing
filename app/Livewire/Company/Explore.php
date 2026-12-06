<?php

namespace App\Livewire\Company;

use App\Http\Resources\TalentPublicResource;
use App\Livewire\Concerns\GuardsTalentAccess;
use App\Models\Category;
use App\Models\City;
use App\Models\Language;
use App\Models\Niche;
use App\Models\TalentProfile;
use App\Services\CompanyActions;
use App\Services\TalentSearch;
use Livewire\Attributes\Layout;
use Livewire\Attributes\Url;
use Livewire\Component;
use Livewire\WithPagination;

/** Recherche libre avec filtres (tiroir sur mobile), tri et cartes avec aperçu vidéo. */
#[Layout('components.layouts.dashboard')]
class Explore extends Component
{
    use GuardsTalentAccess, WithPagination;

    #[Url] public string $q = '';
    #[Url] public string $category = '';
    #[Url] public array $niches = [];
    #[Url] public array $languages = [];
    #[Url] public string $country = '';
    #[Url] public string $region = '';
    #[Url] public bool $travel = false;
    #[Url] public bool $remote = false;
    #[Url] public bool $verified = false;
    #[Url] public bool $available_week = false;
    #[Url] public string $price_max = '';
    #[Url] public string $experience = '';
    #[Url] public string $rating = '';
    #[Url] public string $tier = '';
    #[Url] public array $details = [];
    #[Url] public string $sort = 'relevance';

    public function updating($name): void
    {
        if ($name !== 'page') {
            $this->resetPage();
        }
    }

    public function resetFilters(): void
    {
        $this->reset(['q', 'category', 'niches', 'languages', 'country', 'region', 'travel', 'remote', 'verified', 'available_week', 'price_max', 'experience', 'rating', 'tier', 'details', 'sort']);
    }

    public function toggleFavorite(string $uuid): void
    {
        $talent = TalentProfile::published()->where('uuid', $uuid)->firstOrFail();
        $on = app(CompanyActions::class)->toggleFavorite(auth()->user()->company, $talent);
        $this->dispatch('toast', type: 'success', text: $on ? __('Ajouté aux favoris') : __('Retiré des favoris'));
    }

    public function render(TalentSearch $search)
    {
        $filters = $this->only(['q', 'category', 'niches', 'languages', 'country', 'region', 'travel', 'remote', 'verified', 'available_week', 'price_max', 'experience', 'rating', 'tier', 'details', 'sort']);
        $results = $search->query($filters)->with(TalentPublicResource::cardRelations())->paginate(18);

        // Statistique « apparitions dans les recherches »
        TalentProfile::whereIn('id', $results->pluck('id'))->increment('search_appearances');

        $group = Category::where('slug', $this->category)->value('attribute_group');
        $company = auth()->user()->company;
        $favIds = $company ? \DB::table('favorite_list_items')->whereIn('favorite_list_id', $company->favoriteLists()->select('id'))->pluck('talent_profile_id')->all() : [];

        return view('livewire.company.explore', [
            'results' => $results,
            'cards' => collect($results->items())->map(fn ($t) => (new TalentPublicResource($t))->resolve() + ['fav' => in_array($t->id, $favIds)]),
            'categories' => Category::active()->roots()->get(),
            'allNiches' => Niche::visible()->get(),
            'allLanguages' => Language::orderBy('sort')->get(),
            'regions' => TalentProfile::published()->whereNotNull('region')->distinct()->orderBy('region')->pluck('region'),
            'countries' => City::distinct()->orderBy('country')->pluck('country'),
            'attributeFields' => $group ? config("talent_attributes.$group", []) : [],
            'activeCount' => collect($filters)->except('sort')->filter(fn ($v) => $v !== '' && $v !== false && $v !== [])->count(),
        ])->title(__('Explorer les talents'));
    }
}
