<x-layouts.dashboard :title="__('Bonjour :name', ['name' => auth()->user()->name])">
    @php
        $statusMap = [
            'draft' => ['badge-muted', __('Brouillon'), __('Terminez votre profil et envoyez-le à l’agence.')],
            'pending' => ['badge-warning', __('En attente de validation'), __('L’agence vérifie votre profil. Vous serez prévenu(e) par e-mail.')],
            'changes_requested' => ['badge-warning', __('Modifications demandées'), $profile->admin_message],
            'published' => ['badge-success', __('Publié'), __('Votre profil est visible par les marques vérifiées.')],
            'suspended' => ['badge-danger', __('Suspendu'), __('Contactez l’agence pour plus d’informations.')],
        ];
        [$badge, $label, $help] = $statusMap[$profile->status];
    @endphp
    <div class="grid lg:grid-cols-3 gap-4">
        <div class="card p-6 lg:col-span-2 relative overflow-hidden">
            <div class="absolute -top-20 -end-20 size-60 rounded-full bg-[var(--u2)] opacity-20 blur-3xl"></div>
            <div class="flex flex-wrap items-center gap-2">
                <span class="badge {{ $badge }}">{{ $label }}</span>
                @if($profile->is_verified)<span class="badge badge-verified"><x-icon name="badge-check" class="size-3.5" /> {{ __('Vérifié par :agency', ['agency' => agency_name()]) }}</span>@endif
                @if($profile->isPro())<span class="badge badge-pro">PRO</span>@endif
            </div>
            <h2 class="mt-4 font-display text-2xl font-bold">{{ $profile->publicName() }}</h2>
            <p class="text-sm text-muted mt-1">{{ __('C’est ainsi que les marques vous voient : votre identité reste protégée.') }}</p>
            <p class="mt-4 text-sm">{{ $help }}</p>
            <div class="mt-6 flex flex-wrap gap-2">
                @if(in_array($profile->status, ['draft', 'changes_requested']))
                    <a href="{{ route('talent.onboarding') }}" class="btn btn-primary">{{ __('Continuer mon profil') }}</a>
                @else
                    <a href="{{ route('talent.profile') }}" class="btn btn-primary">{{ __('Modifier mon profil') }}</a>
                @endif
                <a href="{{ route('talent.videos') }}" class="btn btn-secondary"><x-icon name="upload" class="size-4" /> {{ __('Ajouter une vidéo') }}</a>
            </div>
        </div>
        <div class="card p-6">
            <p class="text-sm font-semibold">{{ __('Complétion du profil') }}</p>
            <div class="mt-4 flex items-center gap-4">
                <div class="ring-score" style="--size: 88px" x-data="ring({{ $completion['score'] }})"><span class="text-lg">{{ $completion['score'] }}%</span></div>
                <p class="text-sm text-muted">{{ __('Les profils complets remontent en tête des résultats.') }}</p>
            </div>
            @if(count($completion['tips']))
                <ul class="mt-4 space-y-2 text-sm">
                    @foreach(array_slice($completion['tips'], 0, 3) as $tip)<li class="flex gap-2 text-muted"><x-icon name="sparkles" class="size-4 shrink-0 text-[var(--u2)]" />{{ $tip }}</li>@endforeach
                </ul>
            @endif
        </div>
    </div>

    <div class="mt-4 grid grid-cols-2 lg:grid-cols-4 gap-3">
        @foreach($stats as $s)
            <div class="card p-5"><x-icon :name="$s['icon']" class="size-5 text-muted" /><p class="mt-3 font-display text-3xl font-bold" x-data="counter({{ $s['value'] }})" x-text="display">{{ $s['value'] }}</p><p class="text-xs text-muted mt-1">{{ $s['label'] }}</p></div>
        @endforeach
    </div>

    <div class="mt-4 grid lg:grid-cols-2 gap-4">
        <div class="card p-6">
            <div class="flex items-center justify-between"><h3 class="font-semibold">{{ __('Castings pour vous') }}</h3><a href="{{ route('talent.castings') }}" class="text-sm text-muted hover:text-fg">{{ __('Tout voir') }}</a></div>
            <div class="mt-4 space-y-3">
                @forelse($castings as $c)
                    <a href="{{ route('talent.castings.show', $c['casting']) }}" class="flex items-center justify-between gap-3 p-3 rounded-xl bg-surface hover:bg-surface-strong">
                        <div class="min-w-0"><p class="font-medium text-sm truncate">{{ $c['casting']->title }}</p><p class="text-xs text-muted">{{ $c['casting']->deadline?->translatedFormat('d M') }}</p></div>
                        <div class="ring-score shrink-0" style="--size:44px" x-data="ring({{ $c['score'] }})"><span class="text-[11px]">{{ $c['score'] }}%</span></div>
                    </a>
                @empty
                    <p class="text-sm text-muted">{{ $profile->status === 'published' ? __('Aucun casting correspondant pour le moment.') : __('Les castings apparaîtront ici une fois votre profil publié.') }}</p>
                @endforelse
            </div>
        </div>
        <div class="card p-6">
            <div class="flex items-center justify-between"><h3 class="font-semibold">{{ __('Mes candidatures') }}</h3><a href="{{ route('talent.applications') }}" class="text-sm text-muted hover:text-fg">{{ __('Tout voir') }}</a></div>
            <div class="mt-4 space-y-3">
                @forelse($applications as $a)
                    <div class="flex items-center justify-between gap-3 p-3 rounded-xl bg-surface"><p class="text-sm truncate">{{ $a->casting->title }}</p><span class="badge badge-muted shrink-0">{{ __('application.'.$a->status) }}</span></div>
                @empty
                    <p class="text-sm text-muted">{{ __('Vous n’avez pas encore postulé.') }}</p>
                @endforelse
            </div>
        </div>
    </div>
</x-layouts.dashboard>
