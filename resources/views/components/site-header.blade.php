@php
    $user = auth()->user();
    $nav = [
        ['label' => __('Univers'), 'route' => 'universes.index'],
        ['label' => __('Squad Builder'), 'route' => 'squad.demo'],
        ['label' => __('Castings'), 'route' => 'castings.index'],
        ['label' => __('Offres'), 'route' => 'offers.index'],
        ['label' => __('Entreprises'), 'route' => 'companies.landing'],
        ['label' => __('Talents'), 'route' => 'talents.landing'],
    ];
@endphp
<header x-data="{ open: false, scrolled: false }" x-init="scrolled = scrollY > 10" @scroll.window="scrolled = scrollY > 10"
        class="fixed inset-x-0 top-0 z-50 transition-all duration-500" :class="scrolled ? 'py-2' : 'py-4'">
    <div class="mx-auto max-w-7xl px-4 sm:px-6">
        <div class="flex items-center justify-between gap-4 rounded-full px-4 py-2 transition-all duration-500"
             :class="scrolled ? 'glass shadow-2xl shadow-black/30' : ''">
            <a href="{{ route('home') }}" wire:navigate class="flex items-center gap-2 shrink-0" aria-label="{{ platform_name() }} — {{ __('Accueil') }}">
                <x-logo class="h-9 sm:h-10" />
            </a>

            <nav class="hidden lg:flex items-center gap-1" aria-label="{{ __('Navigation principale') }}">
                @foreach($nav as $item)
                    <a href="{{ route($item['route']) }}" wire:navigate
                       class="px-3.5 py-2 rounded-full text-sm font-medium transition {{ request()->routeIs($item['route'].'*') ? 'text-fg bg-surface-strong' : 'text-muted hover:text-fg' }}">
                        {{ $item['label'] }}
                    </a>
                @endforeach
            </nav>

            <div class="flex items-center gap-2">
                <x-locale-switcher class="hidden sm:block" />
                <button type="button" @click="$store.theme.toggle()" class="btn-ghost size-10 grid place-items-center rounded-full" :aria-label="$store.theme.light ? '{{ __('Mode sombre') }}' : '{{ __('Mode clair') }}'">
                    <x-icon name="sun" class="size-[18px]" x-show="!$store.theme.light" />
                    <x-icon name="moon" class="size-[18px]" x-show="$store.theme.light" x-cloak />
                </button>
                @auth
                    <a href="{{ $user->dashboardRoute() }}" class="btn btn-primary btn-sm hidden sm:inline-flex">{{ __('Mon espace') }}</a>
                @else
                    <a href="{{ route('login') }}" class="btn btn-ghost btn-sm hidden sm:inline-flex">{{ __('Connexion') }}</a>
                    <a href="{{ route('register.company') }}" class="btn btn-primary btn-sm hidden sm:inline-flex">{{ __('Trouver des talents') }}</a>
                @endauth
                <button type="button" class="lg:hidden size-10 grid place-items-center rounded-full bg-surface-strong" @click="open = !open" :aria-expanded="open" aria-label="{{ __('Menu') }}">
                    <x-icon name="menu" x-show="!open" />
                    <x-icon name="x" x-show="open" x-cloak />
                </button>
            </div>
        </div>
    </div>

    {{-- Menu mobile plein écran --}}
    <div x-show="open" x-cloak x-transition.opacity.duration.300ms class="lg:hidden fixed inset-0 top-0 -z-10 bg-page/95 backdrop-blur-xl pt-24 px-6 pb-10 overflow-y-auto">
        <nav class="flex flex-col gap-1" aria-label="{{ __('Navigation mobile') }}">
            @foreach($nav as $i => $item)
                <a href="{{ route($item['route']) }}" wire:navigate @click="open=false"
                   class="font-display text-3xl font-semibold py-3 border-b border-line flex items-center justify-between"
                   x-show="open" x-transition:enter="transition duration-500" x-transition:enter-start="opacity-0 translate-y-4" style="transition-delay: {{ $i * 50 }}ms">
                    {{ $item['label'] }} <x-icon name="arrow-right" class="size-5 text-muted rtl:rotate-180" />
                </a>
            @endforeach
        </nav>
        <div class="mt-8 grid gap-3">
            @auth
                <a href="{{ $user->dashboardRoute() }}" class="btn btn-primary btn-lg">{{ __('Mon espace') }}</a>
            @else
                <a href="{{ route('register.company') }}" class="btn btn-primary btn-lg">{{ __('Je cherche des talents') }}</a>
                <a href="{{ route('register.talent') }}" class="btn btn-secondary btn-lg">{{ __('Je suis un talent') }}</a>
                <a href="{{ route('login') }}" class="btn btn-ghost">{{ __('Connexion') }}</a>
            @endauth
            <x-locale-switcher class="mt-4" />
        </div>
    </div>
</header>
