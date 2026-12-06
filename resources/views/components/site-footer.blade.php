<footer class="relative mt-24 border-t border-line">
    <div class="mx-auto max-w-7xl px-4 sm:px-6 py-16 grid gap-12 md:grid-cols-12">
        <div class="md:col-span-4">
            <x-logo class="h-12" />
            <p class="mt-5 text-sm text-muted max-w-xs leading-relaxed">{{ __('Le lieu où les marques montent leur équipe de production vidéo, du scénario au live shopping, avec des talents vérifiés par :agency.', ['agency' => agency_name()]) }}</p>
            @if($wa = whatsapp_link(__('Bonjour, je souhaite en savoir plus sur :name', ['name' => platform_name()])))
                <a href="{{ $wa }}" target="_blank" rel="noopener" class="btn btn-secondary btn-sm mt-6"><x-icon name="whatsapp" class="size-4" /> {{ __('Écrire à l’agence') }}</a>
            @endif
        </div>
        <div class="md:col-span-2">
            <h3 class="text-sm font-semibold mb-4">{{ __('Marques') }}</h3>
            <ul class="space-y-2.5 text-sm text-muted">
                <li><a class="hover:text-fg" href="{{ route('companies.landing') }}">{{ __('Pour les entreprises') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('squad.demo') }}">{{ __('Squad Builder') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('simulator') }}">{{ __('Simulateur') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('offers.index') }}">{{ __('Offres & tarifs') }}</a></li>
            </ul>
        </div>
        <div class="md:col-span-2">
            <h3 class="text-sm font-semibold mb-4">{{ __('Talents') }}</h3>
            <ul class="space-y-2.5 text-sm text-muted">
                <li><a class="hover:text-fg" href="{{ route('talents.landing') }}">{{ __('Rejoindre') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('castings.index') }}">{{ __('Castings') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('universes.index') }}">{{ __('Univers') }}</a></li>
            </ul>
        </div>
        <div class="md:col-span-2">
            <h3 class="text-sm font-semibold mb-4">{{ __('Catégories') }}</h3>
            <ul class="space-y-2.5 text-sm text-muted">
                @foreach(\App\Models\Category::active()->roots()->limit(7)->get() as $cat)
                    <li><a class="hover:text-fg" href="{{ route('categories.show', $cat) }}">{{ $cat->t('name') }}</a></li>
                @endforeach
            </ul>
        </div>
        <div class="md:col-span-2">
            <h3 class="text-sm font-semibold mb-4">{{ agency_name() }}</h3>
            <ul class="space-y-2.5 text-sm text-muted">
                <li><a class="hover:text-fg" href="{{ route('pages.show', 'a-propos') }}">{{ __('À propos') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('contact') }}">{{ __('Contact') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('pages.show', 'faq') }}">{{ __('FAQ') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('pages.show', 'cgu') }}">{{ __('CGU') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('pages.show', 'confidentialite') }}">{{ __('Confidentialité') }}</a></li>
                <li><a class="hover:text-fg" href="{{ route('pages.show', 'mentions-legales') }}">{{ __('Mentions légales') }}</a></li>
            </ul>
        </div>
    </div>
    <div class="border-t border-line">
        <div class="mx-auto max-w-7xl px-4 sm:px-6 py-6 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-muted">
            <p>© {{ date('Y') }} {{ agency_name() }} — {{ __('Tous droits réservés.') }}</p>
            <p>{{ __('Talents vérifiés · Coordonnées protégées · Paiement sécurisé') }}</p>
        </div>
    </div>
</footer>
