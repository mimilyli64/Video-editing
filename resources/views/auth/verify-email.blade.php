<x-auth-shell :title="__('Confirmez votre e-mail')" :subtitle="__('Nous vous avons envoyé un lien de confirmation. Pensez à vérifier vos spams.')">
    <div class="space-y-3">
        <form method="POST" action="{{ route('verification.send') }}">@csrf<button class="btn btn-primary btn-lg w-full">{{ __('Renvoyer le lien') }}</button></form>
        <a href="{{ auth()->user()->dashboardRoute() }}" class="btn btn-secondary btn-lg w-full">{{ __('Continuer vers mon espace') }}</a>
    </div>
</x-auth-shell>
