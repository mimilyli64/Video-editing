<x-auth-shell :title="__('Nouveau mot de passe')">
    <form method="POST" action="{{ route('password.update') }}" class="space-y-4">
        @csrf
        <input type="hidden" name="token" value="{{ $token }}">
        <x-input name="email" type="email" :label="__('E-mail')" :value="$email" required />
        <x-input name="password" type="password" :label="__('Nouveau mot de passe')" autocomplete="new-password" required />
        <x-input name="password_confirmation" type="password" :label="__('Confirmer')" autocomplete="new-password" required />
        <button class="btn btn-primary btn-lg w-full">{{ __('Enregistrer') }}</button>
    </form>
</x-auth-shell>
