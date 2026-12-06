<x-auth-shell :title="__('Rejoignez les talents :name', ['name' => platform_name()])" :subtitle="__('Gratuit. 5 minutes pour créer votre compte, puis votre profil en 5 étapes.')" side="talent">
    <form method="POST" action="{{ route('register.talent') }}" class="space-y-4">
        @csrf <x-honeypot />
        <div class="grid grid-cols-2 gap-3">
            <x-input name="name" :label="__('Prénom')" autocomplete="given-name" required />
            <x-input name="last_name" :label="__('Nom')" autocomplete="family-name" required />
        </div>
        <x-input name="email" type="email" :label="__('E-mail')" autocomplete="email" required />
        <x-input name="phone" type="tel" :label="__('Téléphone (facultatif)')" autocomplete="tel" :hint="__('Visible uniquement par l’agence.')" />
        <x-input name="password" type="password" :label="__('Mot de passe')" autocomplete="new-password" :hint="__('8 caractères minimum.')" required />
        <x-input name="password_confirmation" type="password" :label="__('Confirmer le mot de passe')" autocomplete="new-password" required />
        <label class="flex items-start gap-3 text-sm text-muted">
            <input type="checkbox" name="terms" value="1" class="accent-[var(--u2)] size-4 mt-0.5" required>
            <span>{!! __('J’accepte les <a href=":cgu" class="underline text-fg" target="_blank">CGU</a> et la <a href=":privacy" class="underline text-fg" target="_blank">politique de confidentialité</a>.', ['cgu' => route('pages.show', 'cgu'), 'privacy' => route('pages.show', 'confidentialite')]) !!}</span>
        </label>
        @error('terms')<p class="field-error">{{ $message }}</p>@enderror
        <button class="btn btn-primary btn-lg w-full">{{ __('Créer mon compte talent') }}</button>
        <p class="text-center text-sm text-muted">{{ __('Déjà inscrit ?') }} <a href="{{ route('login') }}" class="underline text-fg">{{ __('Connexion') }}</a></p>
    </form>
</x-auth-shell>
