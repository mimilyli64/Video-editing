<div>
    <div class="flex flex-wrap items-center justify-between gap-3 mb-6">
        <p class="text-sm text-muted">
            @if(! $approved){{ __('Vos castings seront publiés dès la validation de votre compte.') }}
            @elseif($remaining !== null){{ __(':n casting(s) restant(s) ce mois-ci', ['n' => $remaining]) }}
            @else{{ __('Publiez un casting : les talents correspondants postulent avec une vidéo de 30 s.') }}@endif
        </p>
        <button wire:click="create" class="btn btn-primary"><x-icon name="plus" class="size-4" /> {{ __('Nouveau casting') }}</button>
    </div>

    <div class="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        @forelse($castings as $c)
            <article class="card p-5 flex flex-col" wire:key="cast-{{ $c->id }}">
                <div class="flex items-start justify-between gap-3">
                    <span class="badge {{ ['open' => 'badge-success', 'pending' => 'badge-warning', 'closed' => 'badge-muted', 'draft' => 'badge-muted'][$c->status] ?? 'badge-muted' }}">{{ __('casting_status.'.$c->status) }}</span>
                    @if($c->new_count)<span class="badge badge-pro">{{ trans_choice(':n nouvelle|:n nouvelles', $c->new_count, ['n' => $c->new_count]) }}</span>@endif
                </div>
                <h3 class="font-semibold mt-3 line-clamp-2">{{ $c->title }}</h3>
                <p class="text-xs text-muted mt-1">{{ $c->category?->t('name') }}@if($c->niche) · {{ $c->niche->t('name') }}@endif</p>
                <div class="mt-4 grid grid-cols-3 gap-2 text-center text-xs">
                    <div class="rounded-xl bg-surface p-2"><p class="font-display text-lg font-bold">{{ $c->applications_count }}</p><p class="text-muted">{{ __('candidatures') }}</p></div>
                    <div class="rounded-xl bg-surface p-2"><p class="font-semibold text-sm mt-1">{{ $c->budget_max ? money($c->budget_max, $c->currency) : '—' }}</p><p class="text-muted">{{ __('budget') }}</p></div>
                    <div class="rounded-xl bg-surface p-2"><p class="font-semibold text-sm mt-1">{{ $c->deadline?->translatedFormat('d M') ?? '—' }}</p><p class="text-muted">{{ __('limite') }}</p></div>
                </div>
                <div class="mt-auto pt-4 flex flex-wrap gap-2">
                    @if($approved)<a href="{{ route('company.castings.board', $c) }}" wire:navigate class="btn btn-primary btn-sm flex-1"><x-icon name="kanban" class="size-4" /> {{ __('Candidatures') }}</a>@endif
                    <button wire:click="edit({{ $c->id }})" class="btn btn-secondary btn-sm" aria-label="{{ __('Modifier') }}"><x-icon name="edit" class="size-4" /></button>
                    @if($c->status === 'open')<button wire:click="close({{ $c->id }})" wire:confirm="{{ __('Clôturer ce casting ? Les talents ne pourront plus postuler.') }}" class="btn btn-ghost btn-sm text-muted">{{ __('Clôturer') }}</button>
                    @elseif($c->status === 'closed' && $approved)<button wire:click="reopen({{ $c->id }})" class="btn btn-ghost btn-sm text-muted">{{ __('Rouvrir') }}</button>@endif
                </div>
            </article>
        @empty
            <div class="col-span-full card p-10 text-center">
                <x-icon name="megaphone" class="size-10 mx-auto text-muted" />
                <p class="mt-3 font-semibold">{{ __('Aucun casting pour l’instant') }}</p>
                <p class="text-sm text-muted mt-1 max-w-md mx-auto">{{ __('Décrivez votre besoin en 2 minutes : les créateurs vous envoient leur candidature vidéo, vous triez dans un tableau Kanban.') }}</p>
            </div>
        @endforelse
    </div>

    {{-- Formulaire (panneau) --}}
    <div x-data x-show="$wire.showForm" x-cloak class="fixed inset-0 z-50 flex justify-end" role="dialog" aria-modal="true" @keydown.escape.window="$wire.showForm = false">
        <div class="absolute inset-0 bg-black/60" @click="$wire.showForm = false"></div>
        <form wire:submit="save" class="relative w-full max-w-xl h-full overflow-y-auto bg-page border-s border-line p-6 sm:p-8 space-y-4"
              x-show="$wire.showForm" x-transition:enter="transition duration-300" x-transition:enter-start="translate-x-full rtl:-translate-x-full">
            <div class="flex items-center justify-between">
                <h2 class="font-display text-2xl font-bold">{{ $editingId ? __('Modifier le casting') : __('Nouveau casting') }}</h2>
                <button type="button" @click="$wire.showForm = false" aria-label="{{ __('Fermer') }}"><x-icon name="x" /></button>
            </div>
            <x-input name="form.title" model="form.title" :label="__('Titre')" :placeholder="__('Ex. 5 vidéos UGC pour notre nouveau sérum')" />
            <div>
                <label class="field-label" for="f-desc">{{ __('Description du projet') }}</label>
                <textarea id="f-desc" wire:model="form.description" rows="5" class="field" placeholder="{{ __('Produit, nombre de vidéos, plateformes, ton, livrables…') }}"></textarea>
                @error('form.description')<p class="field-error">{{ $message }}</p>@enderror
                <p class="text-xs text-muted mt-1.5">{{ __('Les coordonnées (e-mail, téléphone, réseaux) sont masquées automatiquement : tout passe par l’agence.') }}</p>
            </div>
            <div class="grid sm:grid-cols-2 gap-4">
                <div>
                    <label class="field-label">{{ __('Catégorie') }}</label>
                    <select wire:model="form.category_id" class="field"><option value="">—</option>@foreach($categories as $cat)<option value="{{ $cat->id }}">{{ $cat->parent_id ? '— ' : '' }}{{ $cat->t('name') }}</option>@endforeach</select>
                    @error('form.category_id')<p class="field-error">{{ $message }}</p>@enderror
                </div>
                <div>
                    <label class="field-label">{{ __('Univers / niche') }}</label>
                    <select wire:model="form.niche_id" class="field"><option value="">—</option>@foreach($niches as $n)<option value="{{ $n->id }}">{{ $n->t('name') }}</option>@endforeach</select>
                </div>
                <div class="grid grid-cols-[1fr_1fr_80px] gap-2 sm:col-span-2">
                    <x-input name="form.budget_min" model="form.budget_min" type="number" min="0" :label="__('Budget min')" />
                    <x-input name="form.budget_max" model="form.budget_max" type="number" min="0" :label="__('Budget max')" />
                    <div><label class="field-label">&nbsp;</label><select wire:model="form.currency" class="field">@foreach(config('platform.currencies') as $code => $sym)<option value="{{ $code }}">{{ $sym }}</option>@endforeach</select></div>
                </div>
                <x-input name="form.deadline" model="form.deadline" type="date" :label="__('Date limite de candidature')" />
                <div>
                    <label class="field-label">{{ __('Langue') }}</label>
                    <select wire:model="form.language_id" class="field"><option value="">{{ __('Peu importe') }}</option>@foreach($languages as $l)<option value="{{ $l->id }}">{{ $l->t('name') }}</option>@endforeach</select>
                </div>
                <div class="sm:col-span-2">
                    <label class="field-label">{{ __('Ville (si tournage sur place)') }}</label>
                    <input wire:model="form.city" list="cities" class="field" placeholder="{{ __('À distance') }}">
                    <datalist id="cities">@foreach($cities as $city)<option value="{{ $city->name }}">@endforeach</datalist>
                </div>
            </div>
            <div>
                <label class="field-label" for="f-crit">{{ __('Critères (facultatif)') }}</label>
                <textarea id="f-crit" wire:model="form.criteria" rows="3" class="field" placeholder="{{ __('Ex. : peau mixte, 25-35 ans, à l’aise face caméra') }}"></textarea>
            </div>
            <div class="flex justify-end gap-2 pt-2">
                <button type="button" @click="$wire.showForm = false" class="btn btn-ghost">{{ __('Annuler') }}</button>
                <button class="btn btn-primary" wire:loading.attr="disabled">{{ $editingId ? __('Enregistrer') : ($approved ? __('Publier le casting') : __('Enregistrer')) }}</button>
            </div>
        </form>
    </div>
</div>
