<x-layouts.app :title="$category->t('name')" :description="__(':count :cat vérifiés par :agency. :desc', ['count' => $count, 'cat' => $category->t('name'), 'agency' => agency_name(), 'desc' => $category->t('description')])">
    @push('head')
        <script type="application/ld+json">{!! json_encode(['@context' => 'https://schema.org', '@type' => 'Service', 'name' => $category->t('name'), 'description' => $category->t('description'), 'provider' => ['@type' => 'Organization', 'name' => agency_name(), 'url' => url('/')], 'areaServed' => ['FR', 'BE', 'CH', 'DZ', 'MA', 'TN'], 'offers' => $prices ? ['@type' => 'AggregateOffer', 'priceCurrency' => config('platform.default_currency')] : null], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) !!}</script>
    @endpush
    <section class="mx-auto max-w-7xl px-4 sm:px-6 pt-36 pb-12">
        <nav class="text-sm text-muted mb-6" aria-label="{{ __('Fil d’Ariane') }}"><a href="{{ route('home') }}" class="hover:text-fg">{{ __('Accueil') }}</a> / <span>{{ $category->t('name') }}</span></nav>
        <div class="grid lg:grid-cols-[1.4fr_1fr] gap-10 items-end">
            <div>
                <span class="size-14 rounded-2xl bg-gradient-brand grid place-items-center text-white"><x-icon :name="$category->icon ?? 'video'" class="size-7" /></span>
                <h1 x-split class="mt-6 font-display text-4xl sm:text-6xl font-bold leading-[1.02]">{{ $category->t('name') }}</h1>
                <p x-reveal class="mt-5 text-lg text-muted max-w-2xl">{{ $category->t('description') }}</p>
            </div>
            <div class="grid grid-cols-2 gap-3">
                <div class="card p-6"><p class="font-display text-5xl font-bold text-gradient" x-data="counter({{ $count }})" x-text="display">{{ $count }}</p><p class="text-sm text-muted mt-1">{{ __('profils disponibles') }}</p></div>
                <div class="card p-6"><p class="font-display text-5xl font-bold text-gradient" x-data="counter({{ $verified }})" x-text="display">{{ $verified }}</p><p class="text-sm text-muted mt-1">{{ __('vérifiés par l’agence') }}</p></div>
            </div>
        </div>
    </section>

    @if($byNiche->count())
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-6">
        <div class="flex flex-wrap gap-2">
            @foreach($byNiche as $n)<a href="{{ route('universes.show', $n['slug']) }}" class="chip">{{ $n['name'] }} <span class="text-fg font-semibold">{{ $n['count'] }}</span></a>@endforeach
        </div>
    </section>
    @endif

    @if($prices)
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-10">
        <div class="card p-8 grid md:grid-cols-[1fr_1.5fr] gap-8 items-center">
            <div><p class="text-sm text-muted">{{ __('Fourchette de prix réelle') }}</p><p class="font-display text-4xl font-bold mt-2">{{ $prices['min'] }} → {{ $prices['max'] }}</p><p class="text-sm text-muted mt-2">{{ __('Prix moyen') }} : {{ $prices['avg'] }}</p></div>
            <ul class="space-y-2">@foreach($prices['examples'] as $ex)<li class="flex justify-between gap-3 border-b border-line pb-2 text-sm"><span class="text-muted">{{ $ex['title'] }}</span><strong>{{ $ex['price'] }}</strong></li>@endforeach</ul>
        </div>
    </section>
    @endif

    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-10">
        <x-section-heading :title="__('Un aperçu des profils')" :subtitle="__('Profils réels et anonymisés. Les vidéos complètes sont réservées aux marques vérifiées.')" />
        <div class="mt-8 grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3 sm:gap-4">
            @forelse($teasers as $t)<x-teaser-card :t="$t" />@empty<p class="text-muted col-span-full">{{ __('Les premiers profils arrivent bientôt.') }}</p>@endforelse
        </div>
        <div class="mt-10 text-center">
            @if(auth()->user()?->isApprovedCompany())
                <a href="{{ route('company.explore', ['category' => $category->slug]) }}" class="btn btn-primary btn-lg">{{ __('Voir les :n profils', ['n' => $count]) }}</a>
            @else
                <a href="{{ route('register.company') }}" class="btn btn-primary btn-lg">{{ __('Voir ces :count créateurs', ['count' => $count]) }} → {{ __('Créer mon compte gratuit') }}</a>
            @endif
        </div>
    </section>
</x-layouts.app>
