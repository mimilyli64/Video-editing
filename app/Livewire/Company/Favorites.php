<?php

namespace App\Livewire\Company;

use App\Http\Resources\TalentPublicResource;
use App\Livewire\Concerns\GuardsTalentAccess;
use App\Models\TalentProfile;
use App\Services\CompanyActions;
use Livewire\Attributes\Layout;
use Livewire\Attributes\Url;
use Livewire\Component;

/** Listes de favoris (ex. « Lancement printemps », « UGC beauté »). */
#[Layout('components.layouts.dashboard')]
class Favorites extends Component
{
    use GuardsTalentAccess;

    #[Url] public ?int $list = null;
    public string $newName = '';
    public string $rename = '';

    public function mount(CompanyActions $actions): void
    {
        $company = auth()->user()->company;
        $actions->defaultList($company);
        $this->list ??= $company->favoriteLists()->oldest()->value('id');
        $this->rename = (string) $company->favoriteLists()->whereKey($this->list)->value('name');
    }

    public function selectList(int $id): void
    {
        $l = auth()->user()->company->favoriteLists()->findOrFail($id);
        $this->list = $l->id;
        $this->rename = $l->name;
    }

    public function createList(): void
    {
        $this->validate(['newName' => ['required', 'string', 'max:60']]);
        $company = auth()->user()->company;
        abort_if($company->favoriteLists()->count() >= 30, 422);
        $l = $company->favoriteLists()->create(['name' => $this->newName]);
        $this->reset('newName');
        $this->selectList($l->id);
    }

    public function renameList(): void
    {
        $this->validate(['rename' => ['required', 'string', 'max:60']]);
        auth()->user()->company->favoriteLists()->findOrFail($this->list)->update(['name' => $this->rename]);
        $this->dispatch('toast', type: 'success', text: __('Liste renommée'));
    }

    public function deleteList(): void
    {
        $company = auth()->user()->company;
        abort_if($company->favoriteLists()->count() <= 1, 422);
        $l = $company->favoriteLists()->findOrFail($this->list);
        foreach ($l->talents as $t) {
            $t->decrement('favorites_count');
        }
        $l->delete();
        $this->selectList($company->favoriteLists()->oldest()->value('id'));
    }

    public function remove(string $uuid): void
    {
        $talent = TalentProfile::where('uuid', $uuid)->firstOrFail();
        app(CompanyActions::class)->toggleFavorite(auth()->user()->company, $talent, $this->list);
    }

    public function moveTo(string $uuid, int $target): void
    {
        $company = auth()->user()->company;
        $from = $company->favoriteLists()->findOrFail($this->list);
        $to = $company->favoriteLists()->findOrFail($target);
        $talent = TalentProfile::where('uuid', $uuid)->firstOrFail();
        $from->talents()->detach($talent->id);
        $to->talents()->syncWithoutDetaching([$talent->id]);
        $this->dispatch('toast', type: 'success', text: __('Déplacé vers « :list »', ['list' => $to->name]));
    }

    public function addListToSquad(): void
    {
        $company = auth()->user()->company;
        $actions = app(CompanyActions::class);
        foreach ($company->favoriteLists()->findOrFail($this->list)->talents()->published()->get() as $t) {
            $actions->addToSquad($company, $t);
        }
        $this->dispatch('toast', type: 'success', text: __('Talents ajoutés à votre squad'));
    }

    public function render()
    {
        $company = auth()->user()->company;
        $lists = $company->favoriteLists()->withCount('talents')->oldest()->get();
        $current = $lists->firstWhere('id', $this->list) ?? $lists->first();
        $talents = $current ? $current->talents()->published()->with(TalentPublicResource::cardRelations())->latest('favorite_list_items.created_at')->get() : collect();

        return view('livewire.company.favorites', [
            'lists' => $lists,
            'current' => $current,
            'talents' => TalentPublicResource::collection($talents)->resolve(),
        ])->title(__('Favoris'));
    }
}
