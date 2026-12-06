<div>
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div>
            <label class="field-label" for="sim-cat">{{ __('Type de créateur') }}</label>
            <select id="sim-cat" wire:model.live="category" class="field">
                <option value="">{{ __('Tous') }}</option>
                @foreach($categories as $c)<option value="{{ $c->slug }}">{{ $c->t('name') }}</option>@endforeach
            </select>
        </div>
        <div>
            <label class="field-label" for="sim-niche">{{ __('Niche') }}</label>
            <select id="sim-niche" wire:model.live="niche" class="field">
                <option value="">{{ __('Toutes') }}</option>
                @foreach($niches as $n)<option value="{{ $n->slug }}">{{ $n->t('name') }}</option>@endforeach
            </select>
        </div>
        <div>
            <label class="field-label" for="sim-lang">{{ __('Langue') }}</label>
            <select id="sim-lang" wire:model.live="language" class="field">
                <option value="">{{ __('Toutes') }}</option>
                @foreach($languages as $l)<option value="{{ $l->code }}">{{ $l->t('name') }}</option>@endforeach
            </select>
        </div>
        <div>
            <label class="field-label" for="sim-budget">{{ __('Budget max') }}</label>
            <select id="sim-budget" wire:model.live="budget" class="field">
                <option value="">{{ __('Peu importe') }}</option>
                @foreach([100, 250, 500, 1000, 2500] as $b)<option value="{{ $b }}">≤ {{ money($b) }}</option>@endforeach
            </select>
        </div>
    </div>

    <div class="mt-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <p class="font-display text-2xl sm:text-3xl font-bold" aria-live="polite">
            <span class="text-gradient" wire:loading.class="opacity-40">{{ $count }}</span>
            {{ trans_choice('{0} créateur correspond à votre recherche|{1} créateur correspond à votre recherche|[2,*] créateurs correspondent à votre recherche', $count) }}
        </p>
        <a href="{{ route('register.company') }}" class="btn btn-primary">
            {{ __('Voir ces :count créateurs', ['count' => $count]) }} → {{ __('Créer mon compte gratuit') }}
        </a>
    </div>

    @if(count($cards))
        <div class="mt-8 grid grid-cols-2 {{ $compact ? 'lg:grid-cols-4' : 'md:grid-cols-3 lg:grid-cols-4' }} gap-3 sm:gap-4" wire:loading.class="opacity-50">
            @foreach($cards as $t)
                <x-teaser-card :t="$t" wire:key="sim-{{ $loop->index }}" />
            @endforeach
        </div>
    @endif
</div>
