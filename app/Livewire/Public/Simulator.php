<?php

namespace App\Livewire\Public;

use App\Models\Category;
use App\Models\Language;
use App\Models\Niche;
use App\Services\ShowcaseService;
use Livewire\Attributes\Url;
use Livewire\Component;

/**
 * Simulateur de recherche ouvert à tous : nombre réel de créateurs correspondants
 * + cartes floutées (aucune donnée identifiante).
 */
class Simulator extends Component
{
    public bool $compact = false;

    #[Url] public string $category = '';
    #[Url] public string $niche = '';
    #[Url] public string $language = '';
    #[Url] public string $budget = '';

    public function render(ShowcaseService $showcase)
    {
        $filters = array_filter(['category' => $this->category, 'niche' => $this->niche, 'language' => $this->language, 'budget' => $this->budget]);

        return view('livewire.public.simulator', [
            'count' => $showcase->count($filters),
            'cards' => $showcase->teasers($filters, $this->compact ? 4 : 12),
            'categories' => Category::active()->roots()->get(),
            'niches' => Niche::visible()->get(),
            'languages' => Language::orderBy('sort')->get(),
        ]);
    }
}
