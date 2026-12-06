<x-auth-shell :title="__('Bon retour 👋')" :subtitle="__('Connectez-vous à votre espace.')">
    <form method="POST" action="{{ route('login') }}" class="space-y-4">
        @csrf
        <x-input name="email" type="email" :label="__('E-mail')" autocomplete="email" required autofocus />
        <x-input name="password" type="password" :label="__('Mot de passe')" autocomplete="current-password" required />
        <div class="flex items-center justify-between text-sm">
            <label class="flex items-center gap-2 text-muted"><input type="checkbox" name="remember" class="accent-[var(--u2)] size-4"> {{ __('Rester connecté') }}</label>
            <a href="{{ route('password.request') }}" class="text-muted hover:text-fg underline">{{ __('Mot de passe oublié ?') }}</a>
        </div>
        <button class="btn btn-primary btn-lg w-full">{{ __('Se connecter') }}</button>
    </form>
    <div class="mt-8 grid grid-cols-2 gap-3 text-sm">
        <a href="{{ route('register.company') }}" class="card card-hover p-4 text-center"><x-icon name="building" class="mx-auto mb-2" />{{ __('Créer un compte marque') }}</a>
        <a href="{{ route('register.talent') }}" class="card card-hover p-4 text-center"><x-icon name="sparkles" class="mx-auto mb-2" />{{ __('Créer un compte talent') }}</a>
    </div>
</x-auth-shell>
