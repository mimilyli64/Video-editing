{{-- Bandeau cookies RGPD : la plateforme n'utilise que des cookies techniques ; aucun traceur publicitaire. --}}
<div x-data="{ show: !localStorage.getItem('cookie_consent') }" x-show="show" x-cloak x-transition
     class="fixed bottom-4 inset-x-4 sm:inset-x-auto sm:end-4 sm:max-w-sm z-[70] glass rounded-2xl p-5 shadow-2xl" role="dialog" aria-label="{{ __('Cookies') }}">
    <p class="text-sm text-muted leading-relaxed">
        {{ __('Nous utilisons uniquement des cookies nécessaires au fonctionnement du site (connexion, langue, sécurité) et des statistiques anonymes.') }}
        <a href="{{ route('pages.show', 'confidentialite') }}" class="underline text-fg">{{ __('En savoir plus') }}</a>
    </p>
    <div class="mt-4 flex gap-2">
        <button class="btn btn-primary btn-sm flex-1" @click="localStorage.setItem('cookie_consent', 'all'); show = false">{{ __('Accepter') }}</button>
        <button class="btn btn-secondary btn-sm flex-1" @click="localStorage.setItem('cookie_consent', 'essential'); show = false">{{ __('Essentiels seulement') }}</button>
    </div>
</div>
