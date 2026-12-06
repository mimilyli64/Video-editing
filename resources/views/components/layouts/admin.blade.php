@props(['title' => null])
@php
    $nav = [
        [__('Pilotage'), [
            ['admin.dashboard', 'chart', __('Tableau de bord')],
            ['admin.companies.index', 'building', __('Entreprises')],
            ['admin.talents.index', 'users', __('Talents')],
            ['admin.videos.index', 'video', __('Vidéos')],
            ['admin.alerts.index', 'alert', __('Alertes')],
        ]],
        [__('Commercial'), [
            ['admin.requests.index', 'briefcase', __('CRM demandes')],
            ['admin.missions.index', 'check-circle', __('Missions')],
            ['admin.castings.index', 'megaphone', __('Castings')],
            ['admin.conversations.index', 'message', __('Conversations')],
            ['admin.reviews.index', 'star', __('Avis')],
            ['admin.orders.index', 'wallet', __('Commandes & factures')],
        ]],
        [__('Vitrine & contenu'), [
            ['admin.showcase.index', 'sparkles', __('Vitrine & à la une')],
            ['admin.content.index', 'layers', __('Études de cas & témoignages')],
            ['admin.offers.index', 'gift', __('Offres & abonnements')],
            ['admin.pages.index', 'file', __('Pages')],
        ]],
        [__('Configuration'), [
            ['admin.taxonomy.index', 'tag', __('Univers & catégories')],
            ['admin.users.index', 'user', __('Utilisateurs')],
            ['admin.settings.index', 'settings', __('Paramètres')],
        ]],
    ];
@endphp
<x-layouts.app :title="$title" noindex bare>
    <div class="min-h-dvh lg:grid lg:grid-cols-[250px_1fr]" x-data="{ menu: false }">
        <aside class="fixed lg:sticky top-0 z-40 h-dvh w-72 lg:w-auto border-e border-line p-5 overflow-y-auto bg-page lg:bg-transparent transition-transform lg:translate-x-0"
               :class="menu ? 'translate-x-0' : '-translate-x-full rtl:translate-x-full'">
            <a href="{{ route('admin.dashboard') }}" class="block mb-2"><x-logo class="h-10" /></a>
            <p class="text-xs text-muted mb-6">{{ __('Back-office') }} · {{ auth()->user()->isAdmin() ? __('Admin') : __('Modérateur') }}</p>
            @foreach($nav as [$group, $items])
                <p class="text-[11px] uppercase tracking-wider text-muted mt-5 mb-2 px-3">{{ $group }}</p>
                @foreach($items as [$route, $icon, $label])
                    @if(Route::has($route))
                        <a href="{{ route($route) }}" class="flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition {{ request()->routeIs(\Illuminate\Support\Str::beforeLast($route, '.').'*') ? 'bg-surface-strong text-fg' : 'text-muted hover:text-fg hover:bg-surface' }}">
                            <x-icon :name="$icon" class="size-4" /> {{ $label }}
                        </a>
                    @endif
                @endforeach
            @endforeach
            <form method="POST" action="{{ route('logout') }}" class="mt-8">@csrf<button class="flex items-center gap-3 px-3 py-2 text-sm text-muted hover:text-fg"><x-icon name="logout" class="size-4" /> {{ __('Déconnexion') }}</button></form>
        </aside>
        <div x-show="menu" x-cloak @click="menu = false" class="fixed inset-0 z-30 bg-black/60 lg:hidden"></div>
        <div class="min-w-0">
            <header class="sticky top-0 z-20 glass !border-x-0 !border-t-0 h-16 flex items-center justify-between gap-3 px-4 sm:px-8">
                <div class="flex items-center gap-3 min-w-0">
                    <button class="lg:hidden size-10 grid place-items-center rounded-full bg-surface-strong" @click="menu = true" aria-label="{{ __('Menu') }}"><x-icon name="menu" /></button>
                    <h1 class="font-display text-lg font-semibold truncate">{{ $title }}</h1>
                </div>
                <div class="flex items-center gap-1">
                    <a href="{{ route('home') }}" class="btn btn-ghost btn-sm hidden sm:inline-flex" target="_blank"><x-icon name="external" class="size-4" /> {{ __('Voir le site') }}</a>
                    <a href="{{ route('notifications.index') }}" class="relative size-10 grid place-items-center rounded-full hover:bg-surface"><x-icon name="bell" class="size-5" />
                        @if($c = auth()->user()->unreadNotifications()->count())<span class="absolute top-1.5 end-1.5 min-w-4 h-4 px-1 rounded-full bg-[var(--u2)] text-[10px] font-bold grid place-items-center text-white">{{ $c }}</span>@endif
                    </a>
                </div>
            </header>
            <div class="p-4 sm:p-8">{{ $slot }}</div>
        </div>
    </div>
</x-layouts.app>
