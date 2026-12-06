<?php

namespace App\Livewire\Company;

use App\Http\Resources\TalentPublicResource;
use App\Livewire\Concerns\GuardsTalentAccess;
use App\Models\TalentProfile;
use App\Services\CompanyActions;
use Illuminate\Support\Facades\DB;
use Livewire\Attributes\Layout;
use Livewire\Attributes\Locked;
use Livewire\Component;

/**
 * Profil talent ANONYMISÉ vu par une entreprise validée.
 * Les données passent exclusivement par TalentPublicResource (liste blanche).
 */
#[Layout('components.layouts.dashboard')]
class TalentShow extends Component
{
    use GuardsTalentAccess;

    #[Locked] public string $uuid;
    public string $nicheFilter = '';
    public string $formatFilter = '';
    public bool $showRequest = false;
    public string $message = '';
    public ?int $pack = null;

    public function mount(string $talent): void
    {
        $this->uuid = $talent;
        $p = $this->talent();
        $user = auth()->user();
        if ($user->isCompany()) {
            $recent = DB::table('profile_views')->where('talent_profile_id', $p->id)->where('user_id', $user->id)->where('created_at', '>', now()->subHour())->exists();
            if (! $recent) {
                DB::table('profile_views')->insert(['talent_profile_id' => $p->id, 'user_id' => $user->id, 'created_at' => now()]);
                $p->increment('views_count');
            }
        }
    }

    protected function talent(): TalentProfile
    {
        $q = TalentProfile::where('uuid', $this->uuid);
        if (! auth()->user()->isStaff()) {
            $q->published();
        }

        return $q->firstOrFail();
    }

    protected function company()
    {
        abort_unless(auth()->user()->isCompany(), 403);

        return auth()->user()->company;
    }

    public function toggleFavorite(): void
    {
        $on = app(CompanyActions::class)->toggleFavorite($this->company(), $this->talent());
        $this->dispatch('toast', type: 'success', text: $on ? __('Ajouté aux favoris') : __('Retiré des favoris'));
    }

    public function addToSquad(): void
    {
        app(CompanyActions::class)->addToSquad($this->company(), $this->talent()->load('primaryCategory'));
        $this->dispatch('toast', type: 'success', text: __('Ajouté à votre squad'));
    }

    public function sendRequest(): void
    {
        $this->validate(['message' => 'nullable|string|max:2000', 'pack' => 'nullable|integer']);
        app(CompanyActions::class)->requestTalent($this->company(), $this->talent(), $this->message, $this->pack);
        $this->reset(['showRequest', 'message', 'pack']);
        $this->dispatch('celebrate');
        $this->dispatch('toast', type: 'success', text: __('Demande envoyée à l’agence ! Nous revenons vers vous très vite.'));
    }

    public function render()
    {
        $p = $this->talent()->load(TalentPublicResource::fullRelations());
        $data = (new TalentPublicResource($p))->additional(['full' => true])->resolve();
        $company = auth()->user()->company;

        $videos = collect($data['videos'])
            ->when($this->nicheFilter, fn ($c) => $c->where('niche_slug', $this->nicheFilter))
            ->when($this->formatFilter, fn ($c) => $c->where('format', $this->formatFilter));

        return view('livewire.company.talent-show', [
            't' => $data,
            'videos' => $videos,
            'videoNiches' => collect($data['videos'])->pluck('niche', 'niche_slug')->filter(),
            'videoFormats' => collect($data['videos'])->pluck('format')->filter()->unique(),
            'isFav' => $company ? app(CompanyActions::class)->isFavorite($company, $p) : false,
            'remaining' => $company ? app(\App\Services\Billing\Quota::class)->requestsRemaining($company) : null,
        ])->title($data['name']);
    }
}
