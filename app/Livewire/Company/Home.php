<?php

namespace App\Livewire\Company;

use App\Http\Resources\TalentPublicResource;
use App\Models\CastingApplication;
use App\Models\Company;
use App\Models\TalentProfile;
use App\Notifications\StatusChanged;
use App\Services\Billing\Quota;
use App\Services\ShowcaseService;
use App\Support\AgencyNotifier;
use App\Support\Settings;
use Livewire\Attributes\Layout;
use Livewire\Component;

/**
 * Accueil entreprise.
 * - En attente : ESPACE D'ATTENTE ACTIF (progression, cartes floutées correspondant à ses besoins,
 *   Best of filigrané, rappel par l'agence, WhatsApp de l'agence). Aucune donnée identifiante.
 * - Validée : tableau de bord (activité, suggestions, raccourcis).
 */
#[Layout('components.layouts.dashboard')]
class Home extends Component
{
    public function mount()
    {
        $company = auth()->user()->company;
        abort_unless($company, 403);
        if (! $company->onboarded) {
            return $this->redirectRoute('company.onboarding', navigate: true);
        }
    }

    public function requestCallback(): void
    {
        $company = auth()->user()->company;
        if ($company->callback_requested_at?->gt(now()->subHours(12))) {
            $this->dispatch('toast', type: 'info', text: __('C’est noté : l’agence vous rappelle très vite.'));

            return;
        }
        $company->forceFill(['callback_requested_at' => now()])->save();
        $company->requests()->create(['type' => 'callback', 'status' => 'new', 'message' => __('Demande de rappel depuis l’espace d’attente.')]);
        AgencyNotifier::notify(new StatusChanged(
            __('Rappel demandé : :company', ['company' => $company->name]),
            [__(':company (:sector) souhaite être rappelée. Téléphone : :phone', ['company' => $company->name, 'sector' => $company->sector, 'phone' => $company->phone])],
            __('Voir l’entreprise'), route('admin.companies.show', $company),
        ));
        $this->dispatch('toast', type: 'success', text: __('Demande envoyée ! L’agence vous rappelle très vite.'));
    }

    protected function waitingData(Company $company, ShowcaseService $showcase): array
    {
        $filters = [];
        $cats = $company->creator_types ?? [];
        $niche = $company->niches()->first();
        $teasers = [];
        foreach ($cats ?: [null] as $cat) {
            $teasers = array_merge($teasers, $showcase->teasers(array_filter(['category' => $cat, 'niche' => $niche?->slug]), 8));
        }
        if (count($teasers) < 4) {
            $teasers = array_merge($teasers, $showcase->teasers(array_filter(['category' => $cats[0] ?? null]), 8));
        }
        if (! $teasers) {
            $teasers = $showcase->teasers([], 8);
        }
        $teasers = collect($teasers)->unique(fn ($t) => json_encode($t))->take(8)->values()->all();
        $matching = collect($cats ?: [null])->sum(fn ($c) => $showcase->count(array_filter(['category' => $c])));

        return [
            'teasers' => $teasers,
            'matching' => $matching,
            'bestOf' => $showcase->bestOf(8),
            'delay' => Settings::get('validation_delay'),
            'niche' => $niche,
        ];
    }

    protected function approvedData(Company $company, Quota $quota): array
    {
        $castingIds = $company->castings()->pluck('id');
        $nicheIds = $company->niches()->pluck('niches.id');
        $suggested = TalentProfile::published()->ranked()
            ->with(TalentPublicResource::cardRelations())
            ->when($nicheIds->count(), fn ($q) => $q->whereHas('niches', fn ($n) => $n->whereIn('niches.id', $nicheIds)))
            ->where('published_at', '>=', now()->subDays(30))->limit(4)->get();
        if ($suggested->count() < 4) {
            $suggested = $suggested->merge(TalentProfile::published()->ranked()->with(TalentPublicResource::cardRelations())->whereNotIn('id', $suggested->pluck('id'))->limit(4 - $suggested->count())->get());
        }

        return [
            'stats' => [
                ['label' => __('Talents en favoris'), 'value' => \DB::table('favorite_list_items')->whereIn('favorite_list_id', $company->favoriteLists()->select('id'))->count(), 'icon' => 'heart', 'route' => 'company.favorites'],
                ['label' => __('Castings actifs'), 'value' => $company->castings()->open()->count(), 'icon' => 'megaphone', 'route' => 'company.castings'],
                ['label' => __('Nouvelles candidatures'), 'value' => CastingApplication::whereIn('casting_id', $castingIds)->where('status', 'received')->count(), 'icon' => 'list', 'route' => 'company.castings'],
                ['label' => __('Demandes en cours'), 'value' => $company->requests()->whereIn('status', ['new', 'in_progress', 'selection_sent'])->count(), 'icon' => 'briefcase', 'route' => 'company.requests'],
            ],
            'suggested' => TalentPublicResource::collection($suggested)->resolve(),
            'requests' => $company->requests()->with('talentProfile.primaryCategory')->limit(5)->get(),
            'remaining' => $quota->requestsRemaining($company),
        ];
    }

    public function render(ShowcaseService $showcase, Quota $quota)
    {
        $company = auth()->user()->company;
        $data = $company->isApproved() ? $this->approvedData($company, $quota) : $this->waitingData($company, $showcase);

        return view('livewire.company.home', $data + ['company' => $company])
            ->title($company->isApproved() ? __('Bonjour :name', ['name' => auth()->user()->name]) : __('Bienvenue sur :platform', ['platform' => platform_name()]));
    }
}
