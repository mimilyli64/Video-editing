<div>
@if($company->isApproved())
    {{-- ═════════ Tableau de bord entreprise validée ═════════ --}}
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        @foreach($stats as $s)
            <a href="{{ Route::has($s['route']) ? route($s['route']) : '#' }}" wire:navigate class="card card-hover p-5">
                <span class="size-10 rounded-xl bg-surface-strong grid place-items-center"><x-icon :name="$s['icon']" class="size-5" /></span>
                <p class="font-display text-3xl font-bold mt-3" x-data="counter({{ $s['value'] }})" x-text="display">{{ $s['value'] }}</p>
                <p class="text-xs text-muted mt-1">{{ $s['label'] }}</p>
            </a>
        @endforeach
    </div>

    <div class="mt-6 grid lg:grid-cols-3 gap-4">
        <a href="{{ route('company.explore') }}" wire:navigate class="card card-hover p-6 relative overflow-hidden lg:col-span-2">
            <div class="aurora opacity-50"></div>
            <div class="relative flex items-center justify-between gap-4">
                <div>
                    <h2 class="font-display text-2xl font-bold">{{ __('Trouvez votre prochain créateur') }}</h2>
                    <p class="text-muted mt-1 text-sm">{{ __('Filtrez par métier, univers, langue, budget et disponibilité.') }}</p>
                </div>
                <span class="btn btn-primary shrink-0"><x-icon name="search" class="size-4" /> {{ __('Explorer') }}</span>
            </div>
        </a>
        <div class="card p-6">
            <p class="text-sm text-muted">{{ __('Demandes de créateurs ce mois-ci') }}</p>
            <p class="font-display text-3xl font-bold mt-2">{{ $remaining === null ? __('Illimitées') : __(':n restantes', ['n' => $remaining]) }}</p>
            <a href="{{ route('company.assisted') }}" class="text-sm underline text-muted hover:text-fg mt-3 inline-block">{{ __('Laisser l’agence choisir pour moi') }}</a>
        </div>
    </div>

    <section class="mt-10">
        <div class="flex items-center justify-between"><h2 class="font-display text-xl font-bold">{{ __('Sélectionnés pour vous') }}</h2><a href="{{ route('company.explore') }}" wire:navigate class="text-sm text-muted hover:text-fg">{{ __('Tout voir') }}</a></div>
        <div class="mt-4 grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
            @forelse($suggested as $t)<x-talent-card :t="$t" favAction="" />@empty<p class="text-sm text-muted col-span-full">{{ __('Les premiers talents arrivent.') }}</p>@endforelse
        </div>
    </section>

    <section class="mt-10 card p-5 sm:p-6">
        <div class="flex items-center justify-between"><h2 class="font-semibold">{{ __('Vos dernières demandes') }}</h2>@if(Route::has('company.requests'))<a href="{{ route('company.requests') }}" wire:navigate class="text-sm text-muted hover:text-fg">{{ __('Tout voir') }}</a>@endif</div>
        <div class="mt-4 divide-y divide-line">
            @forelse($requests as $r)
                <div class="py-3 flex items-center justify-between gap-3 text-sm">
                    <span class="truncate">{{ $r->talentProfile?->publicName() ?? __('request_type.'.$r->type) }}</span>
                    <span class="badge badge-muted shrink-0">{{ __('request_status.'.$r->status) }}</span>
                </div>
            @empty
                <p class="text-sm text-muted">{{ __('Aucune demande pour l’instant. Cliquez sur « Je veux ce créateur » depuis un profil : l’agence s’occupe du reste.') }}</p>
            @endforelse
        </div>
    </section>

@elseif($company->status === 'rejected' || $company->status === 'suspended')
    <div class="card p-8 max-w-2xl">
        <x-icon name="info" class="size-8 text-amber-300" />
        <h2 class="mt-4 font-display text-2xl font-bold">{{ $company->status === 'rejected' ? __('Votre compte n’a pas pu être validé') : __('Votre compte est suspendu') }}</h2>
        @if($company->status_reason)<p class="text-muted mt-3">{{ $company->status_reason }}</p>@endif
        <p class="text-muted mt-3">{{ __('Contactez l’agence pour en savoir plus.') }}</p>
        <div class="mt-6 flex flex-wrap gap-3">
            <a href="{{ route('contact') }}" class="btn btn-primary">{{ __('Contacter l’agence') }}</a>
            @if($wa = whatsapp_link(__('Bonjour, je vous contacte au sujet du compte de :c', ['c' => $company->name])))<a href="{{ $wa }}" target="_blank" rel="noopener" class="btn btn-secondary"><x-icon name="whatsapp" class="size-4" /> WhatsApp</a>@endif
        </div>
    </div>

@else
    {{-- ═════════ ESPACE D'ATTENTE ACTIF ═════════ --}}
    @php
        $steps = [[__('Compte créé'), true], [__('Vérification en cours'), 'current'], [__('Accès débloqué'), false]];
    @endphp
    <section class="card p-6 sm:p-8 relative overflow-hidden">
        <div class="aurora opacity-50"></div>
        <div class="relative">
            <h2 x-split class="font-display text-3xl sm:text-4xl font-bold leading-tight">{{ __('Bienvenue :name, on prépare votre accès', ['name' => auth()->user()->name]) }}</h2>
            <p class="mt-3 text-muted max-w-2xl">{{ __(':agency vérifie chaque marque pour protéger ses talents. Validation :delay.', ['agency' => agency_name(), 'delay' => $delay]) }}</p>

            <ol class="mt-8 grid grid-cols-3 gap-2 sm:gap-4" aria-label="{{ __('Progression de la vérification') }}">
                @foreach($steps as $i => [$label, $state])
                    <li>
                        <div class="h-2 rounded-full overflow-hidden bg-surface-strong">
                            <div class="h-full bg-gradient-brand {{ $state === 'current' ? 'w-1/2 animate-pulse' : ($state ? 'w-full' : 'w-0') }}"></div>
                        </div>
                        <p class="mt-2 text-xs sm:text-sm flex items-center gap-1.5 {{ $state ? 'text-fg font-semibold' : 'text-muted' }}">
                            @if($state === true)<x-icon name="check-circle" class="size-4 text-emerald-400 shrink-0" />
                            @elseif($state === 'current')<x-icon name="clock" class="size-4 text-amber-300 shrink-0" />
                            @else<x-icon name="lock" class="size-4 shrink-0" />@endif
                            {{ $label }}
                        </p>
                    </li>
                @endforeach
            </ol>

            <div class="mt-8 flex flex-wrap gap-3">
                <button wire:click="requestCallback" class="btn btn-primary"><x-icon name="phone" class="size-4" /> {{ __('Être rappelé(e) par l’agence') }}</button>
                @if($wa = whatsapp_link(__('Bonjour, je viens de créer le compte de :c sur :p.', ['c' => $company->name, 'p' => platform_name()])))
                    <a href="{{ $wa }}" target="_blank" rel="noopener" class="btn btn-secondary"><x-icon name="whatsapp" class="size-4" /> {{ __('Écrire à l’agence sur WhatsApp') }}</a>
                @endif
                @if($company->callback_requested_at)<p class="text-xs text-muted self-center">{{ __('Rappel demandé :when', ['when' => $company->callback_requested_at->diffForHumans()]) }}</p>@endif
            </div>
        </div>
    </section>

    <section class="mt-8 grid lg:grid-cols-[1fr_320px] gap-6 items-start">
        <div>
            <div class="flex flex-wrap items-end justify-between gap-3">
                <div>
                    <h2 class="font-display text-2xl font-bold">{{ __('Votre future sélection') }}</h2>
                    <p class="text-sm text-muted mt-1">{{ __(':n créateurs correspondent déjà à vos besoins. Ils seront débloqués dès la validation de votre compte.', ['n' => $matching]) }}</p>
                </div>
                @if(Route::has('company.brief'))<a href="{{ route('company.brief') }}" wire:navigate class="btn btn-secondary btn-sm"><x-icon name="wand" class="size-4" /> {{ __('Préparer mon brief') }}</a>@endif
            </div>
            <div class="mt-5 grid grid-cols-2 md:grid-cols-4 gap-3">
                @forelse($teasers as $t)<x-teaser-card :t="$t" />@empty<p class="text-sm text-muted col-span-full">{{ __('Les premiers profils arrivent bientôt.') }}</p>@endforelse
            </div>
        </div>
        <aside class="card p-5 space-y-4 lg:sticky lg:top-24">
            <h3 class="font-semibold">{{ __('En attendant, vous pouvez…') }}</h3>
            <ul class="space-y-3 text-sm">
                @if(Route::has('company.brief'))<li><a href="{{ route('company.brief') }}" wire:navigate class="flex gap-3 hover:text-fg text-muted"><x-icon name="wand" class="size-5 shrink-0 text-fg" /> {{ __('Décrire votre projet : votre shortlist sera prête à l’ouverture.') }}</a></li>@endif
                @if(Route::has('company.squads'))<li><a href="{{ route('company.squads') }}" wire:navigate class="flex gap-3 hover:text-fg text-muted"><x-icon name="users" class="size-5 shrink-0 text-fg" /> {{ __('Composer votre équipe avec le Squad Builder.') }}</a></li>@endif
                <li><a href="{{ route('company.castings') }}" wire:navigate class="flex gap-3 hover:text-fg text-muted"><x-icon name="megaphone" class="size-5 shrink-0 text-fg" /> {{ __('Préparer un casting (publié après validation).') }}</a></li>
                <li><a href="{{ route('company.profile') }}" wire:navigate class="flex gap-3 hover:text-fg text-muted"><x-icon name="building" class="size-5 shrink-0 text-fg" /> {{ __('Compléter les informations de votre entreprise.') }}</a></li>
            </ul>
        </aside>
    </section>

    @if(count($bestOf))
        <section class="mt-10">
            <h2 class="font-display text-2xl font-bold">{{ __('Best of de nos créateurs') }}</h2>
            <p class="text-sm text-muted mt-1">{{ __('Extraits de 5 secondes. Vidéos complètes et profils après validation.') }}</p>
            <div class="mt-5 flex gap-3 overflow-x-auto snap-x scrollbar-none pb-2">
                @foreach($bestOf as $clip)<div class="snap-start shrink-0 w-44 sm:w-52"><x-best-of-clip :clip="$clip" /></div>@endforeach
            </div>
        </section>
    @endif
@endif
</div>
