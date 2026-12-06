<x-auth-shell :title="__('Mot de passe oublié')" :subtitle="__('Indiquez votre e-mail : nous vous envoyons un lien pour en choisir un nouveau.')">
    <form method="POST" action="{{ route('password.email') }}" class="space-y-4">
        @csrf
        <x-input name="email" type="email" :label="__('E-mail')" required autofocus />
        <button class="btn btn-primary btn-lg w-full">{{ __('Envoyer le lien') }}</button>
        <p class="text-center text-sm"><a href="{{ route('login') }}" class="underline text-muted">{{ __('Retour à la connexion') }}</a></p>
    </form>
</x-auth-shell>
