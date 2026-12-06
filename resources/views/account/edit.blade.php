<x-layouts.dashboard :title="__('Mon compte')">
    <div class="max-w-2xl space-y-4">
        <form method="POST" action="{{ route('account.update') }}" class="card p-6 space-y-4">
            @csrf @method('PUT')
            <h2 class="font-semibold">{{ __('Informations personnelles') }}</h2>
            <p class="text-xs text-muted">{{ __('Ces informations ne sont jamais visibles par les entreprises.') }}</p>
            <div class="grid sm:grid-cols-2 gap-3">
                <x-input name="name" :label="__('Prénom')" :value="old('name', $user->name)" required />
                <x-input name="last_name" :label="__('Nom')" :value="old('last_name', $user->last_name)" />
            </div>
            <x-input name="email" type="email" :label="__('E-mail')" :value="old('email', $user->email)" required />
            <x-input name="phone" type="tel" :label="__('Téléphone')" :value="old('phone', $user->phone)" />
            <div>
                <label class="field-label">{{ __('Langue') }}</label>
                <select name="locale" class="field">@foreach(config('platform.locales') as $c => $l)<option value="{{ $c }}" @selected($user->locale === $c)>{{ $l }}</option>@endforeach</select>
            </div>
            <button class="btn btn-primary">{{ __('Enregistrer') }}</button>
        </form>

        <form method="POST" action="{{ route('account.password') }}" class="card p-6 space-y-4">
            @csrf @method('PUT')
            <h2 class="font-semibold">{{ __('Mot de passe') }}</h2>
            <x-input name="current_password" type="password" :label="__('Mot de passe actuel')" autocomplete="current-password" required />
            <x-input name="password" type="password" :label="__('Nouveau mot de passe')" autocomplete="new-password" required />
            <x-input name="password_confirmation" type="password" :label="__('Confirmer')" autocomplete="new-password" required />
            <button class="btn btn-secondary">{{ __('Modifier le mot de passe') }}</button>
        </form>

        <div class="card p-6 space-y-4">
            <h2 class="font-semibold">{{ __('Mes données (RGPD)') }}</h2>
            <a href="{{ route('account.export') }}" class="btn btn-secondary"><x-icon name="download" class="size-4" /> {{ __('Télécharger mes données') }}</a>
            <form method="POST" action="{{ route('account.destroy') }}" x-data="{ o: false }" class="pt-4 border-t border-line">
                @csrf @method('DELETE')
                <button type="button" @click="o = !o" class="text-sm text-red-400 underline">{{ __('Supprimer mon compte') }}</button>
                <div x-show="o" x-cloak class="mt-4 space-y-3">
                    <p class="text-sm text-muted">{{ __('Cette action est définitive : profil, vidéos et messages seront supprimés.') }}</p>
                    <x-input name="password" type="password" :label="__('Confirmez avec votre mot de passe')" required />
                    <button class="btn btn-danger">{{ __('Supprimer définitivement') }}</button>
                </div>
            </form>
        </div>
    </div>
</x-layouts.dashboard>
