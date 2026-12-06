<x-auth-shell :title="__('Trouvez vos créateurs')" :subtitle="__('Inscription gratuite. Votre compte est vérifié par l’agence (:delay).', ['delay' => \App\Support\Settings::get('validation_delay')])">
    <form method="POST" action="{{ route('register.company') }}" class="space-y-4" x-data="{ step: 1 }">
        @csrf <x-honeypot />
        <div class="flex gap-2 mb-2" aria-hidden="true">
            <span class="h-1.5 flex-1 rounded-full bg-gradient-brand"></span>
            <span class="h-1.5 flex-1 rounded-full transition" :class="step === 2 ? 'bg-gradient-brand' : 'bg-surface-strong'"></span>
        </div>
        <div x-show="step === 1" class="space-y-4">
            <p class="text-sm font-semibold">{{ __('1. Votre entreprise') }}</p>
            <x-input name="company_name" :label="__('Nom de l’entreprise / de la marque')" required />
            <div>
                <label class="field-label" for="f-sector">{{ __('Secteur') }}</label>
                <select id="f-sector" name="sector" class="field" required>
                    <option value="">—</option>
                    @foreach(\App\Models\Niche::visible()->get() as $n)
                        <option value="{{ $n->t('name') }}" @selected(old('sector') === $n->t('name'))>{{ $n->t('name') }}</option>
                    @endforeach
                    <option value="{{ __('Autre') }}">{{ __('Autre') }}</option>
                </select>
                @error('sector')<p class="field-error">{{ $message }}</p>@enderror
            </div>
            <x-input name="website" :label="__('Site web')" placeholder="https://" />
            <x-input name="socials" :label="__('Réseaux de la marque')" placeholder="Instagram, TikTok…" />
            <x-input name="siret" :label="__('SIRET / registre du commerce (facultatif)')" />
            <div>
                <label class="field-label" for="f-need">{{ __('Votre besoin principal') }}</label>
                <textarea id="f-need" name="main_need" rows="3" class="field" required placeholder="{{ __('Ex. 10 vidéos UGC pour lancer notre sérum sur TikTok') }}">{{ old('main_need') }}</textarea>
                @error('main_need')<p class="field-error">{{ $message }}</p>@enderror
            </div>
            <button type="button" class="btn btn-primary btn-lg w-full" @click="step = 2">{{ __('Continuer') }} <x-icon name="arrow-right" class="size-5 rtl:rotate-180" /></button>
        </div>
        <div x-show="step === 2" x-cloak class="space-y-4">
            <p class="text-sm font-semibold">{{ __('2. Vos coordonnées') }}</p>
            <div class="grid grid-cols-2 gap-3">
                <x-input name="name" :label="__('Prénom')" autocomplete="given-name" required />
                <x-input name="last_name" :label="__('Nom')" autocomplete="family-name" />
            </div>
            <x-input name="phone" type="tel" :label="__('Téléphone')" autocomplete="tel" required />
            <x-input name="email" type="email" :label="__('E-mail professionnel')" autocomplete="email" required />
            <x-input name="password" type="password" :label="__('Mot de passe')" autocomplete="new-password" :hint="__('8 caractères minimum.')" required />
            <x-input name="password_confirmation" type="password" :label="__('Confirmer le mot de passe')" autocomplete="new-password" required />
            <label class="flex items-start gap-3 text-sm text-muted">
                <input type="checkbox" name="terms" value="1" class="accent-[var(--u2)] size-4 mt-0.5" required>
                <span>{!! __('J’accepte les <a href=":cgu" class="underline text-fg" target="_blank">CGU</a> et la <a href=":privacy" class="underline text-fg" target="_blank">politique de confidentialité</a>.', ['cgu' => route('pages.show', 'cgu'), 'privacy' => route('pages.show', 'confidentialite')]) !!}</span>
            </label>
            <div class="flex gap-3">
                <button type="button" class="btn btn-secondary btn-lg" @click="step = 1"><x-icon name="arrow-left" class="size-5 rtl:rotate-180" /></button>
                <button class="btn btn-primary btn-lg flex-1">{{ __('Créer mon compte') }}</button>
            </div>
        </div>
        @if($errors->any())
            <div x-init="step = {{ $errors->hasAny(['company_name', 'sector', 'main_need', 'website', 'siret', 'socials']) ? 1 : 2 }}" class="text-sm text-red-400">{{ __('Merci de corriger les champs indiqués.') }}</div>
        @endif
        <p class="text-center text-sm text-muted">{{ __('Déjà inscrit ?') }} <a href="{{ route('login') }}" class="underline text-fg">{{ __('Connexion') }}</a></p>
    </form>
</x-auth-shell>
