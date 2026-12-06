<div x-data="{ drawer: false }" class="lg:grid lg:grid-cols-[280px_1fr] gap-6">
    {{-- Filtres : colonne sur ordinateur, tiroir sur mobile --}}
    <div x-show="drawer" x-cloak class="fixed inset-0 z-40 bg-black/60 lg:hidden" @click="drawer = false"></div>
    <aside class="fixed lg:static inset-y-0 start-0 z-50 w-[86%] max-w-sm lg:w-auto bg-page lg:bg-transparent overflow-y-auto p-5 lg:p-0 transition-transform lg:translate-x-0"
           :class="drawer ? 'translate-x-0' : '-translate-x-full rtl:translate-x-full'" aria-label="{{ __('Filtres') }}">
        <div class="flex items-center justify-between mb-4">
            <h2 class="font-semibold">{{ __('Filtres') }} @if($activeCount)<span class="badge badge-pro ms-1">{{ $activeCount }}</span>@endif</h2>
            <div class="flex gap-2">
                @if($activeCount)<button wire:click="resetFilters" class="text-xs text-muted underline">{{ __('Réinitialiser') }}</button>@endif
                <button class="lg:hidden" @click="drawer = false" aria-label="{{ __('Fermer') }}"><x-icon name="x" /></button>
            </div>
        </div>
        <div class="space-y-5 text-sm">
            <div>
                <label class="field-label">{{ __('Catégorie') }}</label>
                <select wire:model.live="category" class="field"><option value="">{{ __('Toutes') }}</option>@foreach($categories as $c)<option value="{{ $c->slug }}">{{ $c->t('name') }}</option>@endforeach</select>
            </div>
            <div>
                <p class="field-label">{{ __('Niches') }}</p>
                <div class="flex flex-wrap gap-1.5 max-h-44 overflow-y-auto">@foreach($allNiches as $n)<label class="chip !py-1 !px-2.5 !text-xs {{ in_array($n->slug, $niches) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="niches" value="{{ $n->slug }}" class="sr-only">{{ $n->t('name') }}</label>@endforeach</div>
            </div>
            <div>
                <p class="field-label">{{ __('Langues') }}</p>
                <div class="flex flex-wrap gap-1.5">@foreach($allLanguages as $l)<label class="chip !py-1 !px-2.5 !text-xs {{ in_array($l->code, $languages) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="languages" value="{{ $l->code }}" class="sr-only">{{ $l->t('name') }}</label>@endforeach</div>
            </div>
            <div class="grid grid-cols-2 gap-2">
                <div><label class="field-label">{{ __('Pays') }}</label><select wire:model.live="country" class="field"><option value="">—</option>@foreach($countries as $c)<option value="{{ $c }}">{{ $c }}</option>@endforeach</select></div>
                <div><label class="field-label">{{ __('Région') }}</label><select wire:model.live="region" class="field"><option value="">—</option>@foreach($regions as $r)<option value="{{ $r }}">{{ $r }}</option>@endforeach</select></div>
            </div>
            <div>
                <label class="field-label">{{ __('Budget max (« à partir de »)') }}</label>
                <select wire:model.live="price_max" class="field"><option value="">{{ __('Peu importe') }}</option>@foreach([50, 100, 200, 300, 500, 1000, 2000] as $b)<option value="{{ $b }}">≤ {{ money($b) }}</option>@endforeach</select>
            </div>
            <div class="grid grid-cols-2 gap-2">
                <div><label class="field-label">{{ __('Expérience') }}</label><select wire:model.live="experience" class="field"><option value="">—</option>@foreach([1, 2, 3, 5, 10] as $y)<option value="{{ $y }}">{{ $y }}+ {{ __('ans') }}</option>@endforeach</select></div>
                <div><label class="field-label">{{ __('Note min.') }}</label><select wire:model.live="rating" class="field"><option value="">—</option>@foreach([3, 4, 4.5] as $r)<option value="{{ $r }}">{{ $r }}★+</option>@endforeach</select></div>
            </div>
            @if($category === 'influenceur')
                <div><label class="field-label">{{ __('Palier') }}</label><select wire:model.live="tier" class="field"><option value="">—</option>@foreach(['nano', 'micro', 'macro', 'mega'] as $t)<option value="{{ $t }}">{{ __('tier.'.$t) }}</option>@endforeach</select></div>
            @endif
            @foreach($attributeFields as $key => $field)
                @if($field['type'] === 'multi' && is_array($field['options']))
                    <div><p class="field-label">{{ __($field['label']) }}</p>
                        <div class="flex flex-wrap gap-1.5">@foreach($field['options'] as $val => $lab)<label class="chip !py-1 !px-2.5 !text-xs {{ in_array($val, (array) ($details[$key] ?? [])) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="details.{{ $key }}" value="{{ $val }}" class="sr-only">{{ __($lab) }}</label>@endforeach</div>
                    </div>
                @endif
            @endforeach
            <div class="space-y-2.5">
                <label class="flex items-center gap-2"><input type="checkbox" wire:model.live="available_week" class="accent-[var(--u2)] size-4"> {{ __('Disponible cette semaine') }}</label>
                <label class="flex items-center gap-2"><input type="checkbox" wire:model.live="verified" class="accent-[var(--u2)] size-4"> {{ __('Vérifié par l’agence') }}</label>
                <label class="flex items-center gap-2"><input type="checkbox" wire:model.live="travel" class="accent-[var(--u2)] size-4"> {{ __('Peut se déplacer') }}</label>
                <label class="flex items-center gap-2"><input type="checkbox" wire:model.live="remote" class="accent-[var(--u2)] size-4"> {{ __('Travail à distance') }}</label>
            </div>
            <button class="btn btn-primary w-full lg:hidden" @click="drawer = false">{{ __('Voir les :n résultats', ['n' => $results->total()]) }}</button>
        </div>
    </aside>

    <div class="min-w-0">
        <div class="flex flex-col sm:flex-row gap-3 sm:items-center justify-between mb-5">
            <div class="relative flex-1 max-w-md">
                <x-icon name="search" class="size-4 absolute start-4 top-1/2 -translate-y-1/2 text-muted" />
                <input type="search" wire:model.live.debounce.400ms="q" class="field !ps-11" placeholder="{{ __('Mot-clé, code talent (ex. A127)…') }}">
            </div>
            <div class="flex gap-2">
                <button class="btn btn-secondary lg:hidden" @click="drawer = true"><x-icon name="filter" class="size-4" /> {{ __('Filtres') }} @if($activeCount)({{ $activeCount }})@endif</button>
                <select wire:model.live="sort" class="field !w-auto" aria-label="{{ __('Trier') }}">
                    <option value="relevance">{{ __('Pertinence') }}</option><option value="rating">{{ __('Mieux notés') }}</option>
                    <option value="price_asc">{{ __('Prix croissant') }}</option><option value="price_desc">{{ __('Prix décroissant') }}</option><option value="newest">{{ __('Nouveaux') }}</option>
                </select>
            </div>
        </div>
        <p class="text-sm text-muted mb-4">{{ trans_choice(':n talent trouvé|:n talents trouvés', $results->total(), ['n' => $results->total()]) }}</p>
        @if($cards->isEmpty())
            <div class="card p-12 text-center"><x-icon name="search" class="size-10 mx-auto text-muted" /><p class="mt-3 font-semibold">{{ __('Aucun talent ne correspond.') }}</p><p class="text-sm text-muted mt-1">{{ __('Élargissez vos filtres ou laissez l’agence chercher pour vous.') }}</p><a href="{{ route('company.assisted') }}" class="btn btn-primary mt-5">{{ __('Laissez-nous trouver pour vous') }}</a></div>
        @else
            <div class="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-3 sm:gap-4" wire:loading.class="opacity-60">
                @foreach($cards as $t)<x-talent-card :t="$t" />@endforeach
            </div>
            <div class="mt-8">{{ $results->links() }}</div>
        @endif
    </div>
</div>
