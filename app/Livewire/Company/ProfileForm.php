<?php

namespace App\Livewire\Company;

use App\Models\Category;
use App\Models\Niche;
use App\Services\ContactFilter;
use Illuminate\Validation\Rule;
use Livewire\Attributes\Layout;
use Livewire\Component;
use Livewire\WithFileUploads;

/**
 * Onboarding entreprise (après inscription) et page « Mon entreprise ».
 * Accessible même en attente de validation : c'est l'occasion de préparer son besoin.
 */
#[Layout('components.layouts.dashboard')]
class ProfileForm extends Component
{
    use WithFileUploads;

    public string $mode = 'onboarding';
    public string $name = '';
    public string $sector = '';
    public string $size = '';
    public string $website = '';
    public string $socials = '';
    public string $siret = '';
    public string $phone = '';
    public string $main_need = '';
    public string $usual_budget = '';
    public array $creator_types = [];
    public array $niches = [];
    public $logo;

    public const SIZES = ['solo', '2-10', '11-50', '51-200', '200+'];
    public const BUDGETS = ['<500', '500-2000', '2000-5000', '5000-15000', '15000+'];

    public function mount(string $mode = 'onboarding'): void
    {
        $this->mode = $mode;
        $c = auth()->user()->company;
        abort_unless($c, 403);
        if ($mode === 'onboarding' && $c->onboarded) {
            $this->redirectRoute('company.home', navigate: true);
        }
        foreach (['name', 'sector', 'size', 'website', 'socials', 'siret', 'phone', 'main_need', 'usual_budget'] as $f) {
            $this->{$f} = (string) $c->{$f};
        }
        $this->creator_types = $c->creator_types ?? [];
        $this->niches = $c->niches()->pluck('niches.id')->map(fn ($i) => (string) $i)->all();
    }

    public function save()
    {
        $data = $this->validate([
            'name' => ['required', 'string', 'max:120'],
            'sector' => ['required', 'string', 'max:80'],
            'size' => ['nullable', Rule::in(self::SIZES)],
            'website' => ['nullable', 'string', 'max:190'],
            'socials' => ['nullable', 'string', 'max:190'],
            'siret' => ['nullable', 'string', 'max:40'],
            'phone' => ['required', 'string', 'max:30'],
            'main_need' => ['required', 'string', 'max:1000'],
            'usual_budget' => ['nullable', Rule::in(self::BUDGETS)],
            'creator_types' => ['array', 'max:8'],
            'creator_types.*' => ['string', 'exists:categories,slug'],
            'niches' => ['array', 'max:6'],
            'niches.*' => ['integer', 'exists:niches,id'],
            'logo' => ['nullable', 'image', 'max:2048'],
        ]);
        $c = auth()->user()->company;
        unset($data['niches'], $data['logo']);
        if ($this->logo) {
            $data['logo_path'] = $this->logo->store('logos', 'public');
        }
        $data['onboarded'] = true;
        $c->update($data);
        $c->niches()->sync($this->niches);

        if ($this->mode === 'onboarding') {
            return $this->redirectRoute('company.home', navigate: true);
        }
        $this->dispatch('toast', type: 'success', text: __('Informations enregistrées'));
    }

    public function render()
    {
        return view('livewire.company.profile-form', [
            'categories' => Category::where('is_active', true)->whereNull('parent_id')->orderBy('sort')->get(),
            'allNiches' => Niche::where('is_visible', true)->orderBy('sort')->get(),
            'company' => auth()->user()->company,
        ])->title($this->mode === 'onboarding' ? __('Bienvenue !') : __('Mon entreprise'));
    }
}
