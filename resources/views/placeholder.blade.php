<x-layouts.app :title="__('Bientôt disponible')" noindex>
    <section class="min-h-[70vh] grid place-items-center px-6 pt-32 text-center">
        <div>
            <h1 class="font-display text-4xl font-bold">{{ __('Bientôt disponible') }}</h1>
            <p class="mt-3 text-muted">{{ __('Cette page est en cours de construction.') }}</p>
            <a href="{{ route('home') }}" class="btn btn-primary mt-6">{{ __('Retour à l’accueil') }}</a>
        </div>
    </section>
</x-layouts.app>
