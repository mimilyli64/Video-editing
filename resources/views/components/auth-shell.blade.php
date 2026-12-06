@props(['title', 'subtitle' => null, 'side' => 'brand'])
<x-layouts.app :title="$title" bare noindex>
    <div class="min-h-dvh grid lg:grid-cols-2">
        <div class="flex flex-col px-5 sm:px-10 py-8">
            <div class="flex items-center justify-between">
                <a href="{{ route('home') }}" aria-label="{{ __('Accueil') }}"><x-logo class="h-10" /></a>
                <x-locale-switcher />
            </div>
            <div class="flex-1 flex items-center">
                <div class="w-full max-w-md mx-auto py-10">
                    <h1 x-reveal class="font-display text-3xl sm:text-4xl font-bold">{{ $title }}</h1>
                    @if($subtitle)<p x-reveal="80" class="mt-3 text-muted">{{ $subtitle }}</p>@endif
                    <div x-reveal="160" class="mt-8">{{ $slot }}</div>
                </div>
            </div>
        </div>
        <aside class="hidden lg:block relative overflow-hidden m-3 rounded-[2rem] bg-gradient-brand">
            <div class="grain !absolute !opacity-10"></div>
            <div class="absolute inset-0 grid grid-cols-3 gap-4 p-10 rotate-[-8deg] scale-125 opacity-40" aria-hidden="true">
                @for($i = 0; $i < 9; $i++)
                    <div class="vertical rounded-3xl bg-black/30 backdrop-blur" style="animation: float {{ 8 + $i }}s ease-in-out infinite; animation-delay: -{{ $i }}s"></div>
                @endfor
            </div>
            <div class="absolute inset-x-10 bottom-10 text-white">
                @if($side === 'talent')
                    <p class="font-display text-4xl font-bold leading-tight">{{ __('Les marques vous cherchent. On s’occupe de vous trouver des missions.') }}</p>
                    <p class="mt-4 text-white/80">{{ __('Vos coordonnées restent privées. L’agence négocie et sécurise chaque mission.') }}</p>
                @else
                    <p class="font-display text-4xl font-bold leading-tight">{{ __('Des créateurs vérifiés, prêts à tourner pour votre marque.') }}</p>
                    <p class="mt-4 text-white/80">{{ __('Un seul interlocuteur : :agency.', ['agency' => agency_name()]) }}</p>
                @endif
            </div>
        </aside>
    </div>
</x-layouts.app>
