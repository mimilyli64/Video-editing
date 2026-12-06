<?php

namespace App\Livewire\Company;

use App\Models\Casting;
use App\Models\Category;
use App\Models\City;
use App\Models\Language;
use App\Models\Niche;
use App\Notifications\StatusChanged;
use App\Services\Billing\Quota;
use App\Services\ContactFilter;
use App\Support\AgencyNotifier;
use Illuminate\Validation\Rule;
use Livewire\Attributes\Layout;
use Livewire\Component;

/**
 * Castings de l'entreprise. Une entreprise en attente peut PRÉPARER un casting :
 * il est publié automatiquement à la validation de son compte.
 * Les textes passent par le filtre anti-coordonnées (la marque ne doit pas contourner l'agence).
 */
#[Layout('components.layouts.dashboard')]
class Castings extends Component
{
    public bool $showForm = false;
    public ?int $editingId = null;
    public array $form = [];

    public function mount(): void
    {
        $this->resetForm();
        if (request()->boolean('nouveau')) {
            $this->create();
        }
    }

    protected function resetForm(): void
    {
        $this->form = ['title' => '', 'description' => '', 'category_id' => '', 'niche_id' => '', 'budget_min' => '', 'budget_max' => '',
            'currency' => config('platform.default_currency'), 'deadline' => now()->addDays(10)->toDateString(), 'city' => '', 'language_id' => '', 'criteria' => ''];
        $this->editingId = null;
    }

    public function create(): void
    {
        $this->resetForm();
        $this->showForm = true;
    }

    public function edit(int $id): void
    {
        $c = auth()->user()->company->castings()->findOrFail($id);
        $this->editingId = $c->id;
        $this->form = array_map(fn ($v) => $v ?? '', $c->only(array_keys($this->form)));
        $this->form['deadline'] = $c->deadline?->toDateString() ?? '';
        $this->showForm = true;
    }

    public function save(Quota $quota)
    {
        $data = $this->validate([
            'form.title' => ['required', 'string', 'min:5', 'max:120'],
            'form.description' => ['required', 'string', 'min:30', 'max:4000'],
            'form.category_id' => ['required', 'exists:categories,id'],
            'form.niche_id' => ['nullable', 'exists:niches,id'],
            'form.budget_min' => ['nullable', 'numeric', 'min:0', 'max:1000000'],
            'form.budget_max' => ['nullable', 'numeric', 'min:0', 'max:1000000', 'gte:form.budget_min'],
            'form.currency' => ['required', Rule::in(array_keys(config('platform.currencies')))],
            'form.deadline' => ['required', 'date', 'after_or_equal:today', 'before:+6 months'],
            'form.city' => ['nullable', 'string', 'max:80'],
            'form.language_id' => ['nullable', 'exists:languages,id'],
            'form.criteria' => ['nullable', 'string', 'max:2000'],
        ], [], ['form.title' => __('titre'), 'form.description' => __('description'), 'form.category_id' => __('catégorie'), 'form.deadline' => __('date limite'), 'form.budget_max' => __('budget max')])['form'];

        $company = auth()->user()->company;
        $data = array_map(fn ($v) => $v === '' ? null : $v, $data);
        $filter = app(ContactFilter::class);
        foreach (['title', 'description', 'criteria'] as $f) {
            $data[$f] = $filter->filterAndReport($data[$f], $company->user_id, $company, 'casting_'.$f)['text'];
        }

        if ($this->editingId) {
            $casting = $company->castings()->findOrFail($this->editingId);
            $casting->update($data);
            $msg = __('Casting mis à jour');
        } else {
            if (($r = $quota->castingsRemaining($company)) !== null && $r <= 0) {
                $this->addError('form.title', __('Vous avez atteint le nombre de castings inclus dans votre abonnement ce mois-ci.'));

                return;
            }
            $casting = new Casting($data);
            $casting->company_id = $company->id;
            $casting->status = $company->isApproved() ? 'open' : 'pending';
            $casting->save();
            AgencyNotifier::notify(new StatusChanged(
                __('Nouveau casting : :t', ['t' => $casting->title]), [__('Publié par :c.', ['c' => $company->name])], null, null, false,
            ));
            $msg = $company->isApproved() ? __('Casting publié ! Les talents correspondants peuvent postuler.') : __('Casting enregistré : il sera publié dès la validation de votre compte.');
        }
        $this->showForm = false;
        $this->resetForm();
        $this->dispatch('toast', type: 'success', text: $msg);
    }

    public function close(int $id): void
    {
        auth()->user()->company->castings()->findOrFail($id)->update(['status' => 'closed']);
    }

    public function reopen(int $id): void
    {
        $c = auth()->user()->company->castings()->findOrFail($id);
        abort_unless(auth()->user()->isApprovedCompany(), 403);
        $c->update(['status' => 'open', 'deadline' => $c->deadline?->isPast() ? now()->addDays(7) : $c->deadline]);
    }

    public function render(Quota $quota)
    {
        $company = auth()->user()->company;

        return view('livewire.company.castings', [
            'castings' => $company->castings()->with(['category', 'niche'])->withCount(['applications', 'applications as new_count' => fn ($q) => $q->where('status', 'received')])->latest()->get(),
            'categories' => Category::where('is_active', true)->orderBy('sort')->get(),
            'niches' => Niche::where('is_visible', true)->orderBy('sort')->get(),
            'languages' => Language::orderBy('sort')->get(),
            'cities' => City::orderBy('country')->orderBy('region')->get(),
            'remaining' => $quota->castingsRemaining($company),
            'approved' => $company->isApproved(),
        ])->title(__('Mes castings'));
    }
}
