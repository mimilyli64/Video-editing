@props(['title' => null, 'universe' => null])
@php
    $user = auth()->user();
    $unread = $user->unreadNotifications()->count();
    if ($user->isTalent()) {
        $nav = [
            ['talent.dashboard', 'home', __('Accueil')],
            ['talent.profile', 'user', __('Profil')],
            ['talent.videos', 'video', __('Vidéos')],
            ['talent.packs', 'tag', __('Packs')],
            ['talent.availability', 'calendar', __('Disponibilités')],
            ['talent.castings', 'megaphone', __('Castings')],
            ['talent.applications', 'list', __('Candidatures')],
            ['messages.index', 'message', __('Messages')],
            ['talent.reviews', 'star', __('Avis')],
            ['talent.stats', 'chart', __('Statistiques')],
            ['talent.pro', 'crown', __('Talent Pro')],
            ['account.edit', 'settings', __('Compte')],
        ];
        $mobile = ['talent.dashboard', 'talent.videos', 'talent.castings', 'messages.index', 'talent.profile'];
    } else {
        $approved = $user->isApprovedCompany();
        $nav = array_values(array_filter([
            $approved ? ['company.feed', 'play', __('Pour vous')] : ['company.home', 'home', __('Accueil')],
            $approved ? ['company.explore', 'search', __('Explorer')] : null,
            ['company.brief', 'wand', __('Brief & matching')],
            ['company.squads', 'users', __('Squads')],
            $approved ? ['company.favorites', 'heart', __('Favoris')] : null,
            ['company.castings', 'megaphone', __('Castings')],
            ['company.requests', 'briefcase', __('Demandes')],
            ['messages.index', 'message', __('Messages')],
            $approved ? ['company.missions', 'check-circle', __('Missions')] : null,
            ['company.billing', 'wallet', __('Abonnement & factures')],
            ['company.profile', 'building', __('Mon entreprise')],
            ['account.edit', 'settings', __('Compte')],
        ]));
        $mobile = $approved ? ['company.feed', 'company.explore', 'company.squads', 'messages.index', 'company.requests']
                            : ['company.home', 'company.brief', 'company.squads', 'messages.index', 'company.profile'];
    }
    $byRoute = collect($nav)->keyBy(0);
@endphp
<x-layouts.app :title="$title" noindex bare :universe="$universe">
    <div class="min-h-dvh lg:grid lg:grid-cols-[260px_1fr]">
        {{-- Barre latérale (ordinateur) --}}
        <aside class="hidden lg:flex flex-col sticky top-0 h-dvh border-e border-line p-5">
            <a href="{{ route('home') }}" class="mb-8 block"><x-logo class="h-10" /></a>
            <nav class="flex-1 space-y-1 overflow-y-auto scrollbar-none" aria-label="{{ __('Menu de l’espace') }}">
                @foreach($nav as [$route, $icon, $label])
                    @if(Route::has($route))
                    <a href="{{ route($route) }}" wire:navigate
                       class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition {{ request()->routeIs($route.'*') ? 'bg-surface-strong text-fg' : 'text-muted hover:text-fg hover:bg-surface' }}">
                        <x-icon :name="$icon" class="size-[18px]" /> {{ $label }}
                        @if($route === 'messages.index' && ($m = $user->unreadMessagesCount()))<span class="ms-auto badge badge-pro">{{ $m }}</span>@endif
                    </a>
                    @endif
                @endforeach
            </nav>
            <div class="pt-4 border-t border-line space-y-1">
                <div class="flex items-center gap-3 px-3 py-2">
                    <span class="size-9 rounded-full bg-gradient-brand grid place-items-center text-sm font-bold text-white">{{ mb_substr($user->name, 0, 1) }}</span>
                    <div class="min-w-0"><p class="text-sm font-semibold truncate">{{ $user->isCompany() ? $user->company?->name : $user->name }}</p><p class="text-xs text-muted truncate">{{ $user->email }}</p></div>
                </div>
                <form method="POST" action="{{ route('logout') }}">@csrf<button class="w-full flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm text-muted hover:text-fg hover:bg-surface"><x-icon name="logout" class="size-[18px]" /> {{ __('Déconnexion') }}</button></form>
            </div>
        </aside>

        <div class="min-w-0 pb-24 lg:pb-10">
            {{-- En-tête --}}
            <header class="sticky top-0 z-30 glass !border-x-0 !border-t-0">
                <div class="flex items-center justify-between gap-3 px-4 sm:px-8 h-16">
                    <a href="{{ route('home') }}" class="lg:hidden"><x-logo class="h-8" /></a>
                    <h1 class="hidden lg:block font-display text-lg font-semibold truncate">{{ $title }}</h1>
                    <div class="flex items-center gap-1">
                        <x-locale-switcher />
                        <a href="{{ route('notifications.index') }}" class="relative size-10 grid place-items-center rounded-full hover:bg-surface" aria-label="{{ __('Notifications') }}">
                            <x-icon name="bell" class="size-5" />
                            @if($unread)<span class="absolute top-1.5 end-1.5 min-w-4 h-4 px-1 rounded-full bg-[var(--u2)] text-[10px] font-bold grid place-items-center text-white">{{ $unread }}</span>@endif
                        </a>
                        <div x-data="{ o: false }" class="relative lg:hidden" @click.outside="o = false">
                            <button @click="o = !o" class="size-10 grid place-items-center rounded-full bg-surface-strong" aria-label="{{ __('Plus') }}"><x-icon name="menu" /></button>
                            <div x-show="o" x-cloak x-transition class="absolute end-0 mt-2 w-60 glass rounded-2xl p-2 z-50 max-h-[70vh] overflow-y-auto">
                                @foreach($nav as [$route, $icon, $label])
                                    @if(Route::has($route))<a href="{{ route($route) }}" class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm {{ request()->routeIs($route.'*') ? 'bg-surface-strong' : 'text-muted' }}"><x-icon :name="$icon" class="size-4" /> {{ $label }}</a>@endif
                                @endforeach
                                <form method="POST" action="{{ route('logout') }}">@csrf<button class="w-full flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm text-muted"><x-icon name="logout" class="size-4" /> {{ __('Déconnexion') }}</button></form>
                            </div>
                        </div>
                    </div>
                </div>
            </header>

            @if(! $user->hasVerifiedEmail())
                <div class="mx-4 sm:mx-8 mt-4 card px-4 py-3 text-sm flex flex-wrap items-center justify-between gap-3 !border-amber-400/30">
                    <span class="flex items-center gap-2"><x-icon name="mail" class="size-4 text-amber-300" /> {{ __('Confirmez votre adresse e-mail pour profiter de toutes les fonctionnalités.') }}</span>
                    <form method="POST" action="{{ route('verification.send') }}">@csrf<button class="btn btn-secondary btn-sm">{{ __('Renvoyer le lien') }}</button></form>
                </div>
            @endif

            <div class="px-4 sm:px-8 py-6 sm:py-8">
                <h1 class="lg:hidden font-display text-2xl font-bold mb-5">{{ $title }}</h1>
                {{ $slot }}
            </div>
        </div>
    </div>

    {{-- Navigation basse type application (mobile) --}}
    <nav class="bottom-nav lg:hidden glass !border-x-0 !border-b-0" aria-label="{{ __('Navigation rapide') }}">
        <div class="grid grid-cols-5 h-16">
            @foreach($mobile as $r)
                @if(($item = $byRoute->get($r)) && Route::has($r))
                    <a href="{{ route($r) }}" wire:navigate class="flex flex-col items-center justify-center gap-1 text-[11px] font-medium {{ request()->routeIs($r.'*') ? 'text-fg' : 'text-muted' }}">
                        <span class="relative grid place-items-center size-8 rounded-full {{ request()->routeIs($r.'*') ? 'bg-gradient-brand text-white' : '' }}"><x-icon :name="$item[1]" class="size-[18px]" /></span>
                        {{ \Illuminate\Support\Str::limit($item[2], 12) }}
                    </a>
                @endif
            @endforeach
        </div>
    </nav>
</x-layouts.app>
