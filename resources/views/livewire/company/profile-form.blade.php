<div class="max-w-3xl">
    @if($mode === 'onboarding')
        <div class="card p-6 sm:p-8 mb-6 relative overflow-hidden">
            <div class="aurora opacity-40"></div>
            <div class="relative">
                <p class="badge badge-pro">{{ __('2 minutes') }}</p>
                <h2 class="mt-3 font-display text-2xl sm:text-3xl font-bold">{{ __('Parlez-nous de vos besoins') }}</h2>
                <p class="text-muted mt-2">{{ __('Ces informations aident :agency à valider votre compte plus vite et à vous proposer les bons créateurs dès l’ouverture.', ['agency' => agency_name()]) }}</p>
            </div>
        </div>
    @endif

    <form wire:submit="save" class="space-y-6">
        <section class="card p-5 sm:p-6 space-y-4">
            <h3 class="font-semibold">{{ __('Votre entreprise') }}</h3>
            <div class="grid sm:grid-cols-2 gap-4">
                <x-input name="name" model="name" :label="__('Nom de l’entreprise / marque')" />
                <x-input name="sector" model="sector" :label="__('Secteur d’activité')" />
                <div>
                    <label class="field-label" for="f-size">{{ __('Taille') }}</label>
                    <select id="f-size" wire:model="size" class="field"><option value="">—</option>@foreach(\App\Livewire\Company\ProfileForm::SIZES as $s)<option value="{{ $s }}">{{ $s === 'solo' ? __('Indépendant') : $s.' '.__('personnes') }}</option>@endforeach</select>
                </div>
                <x-input name="phone" model="phone" type="tel" :label="__('Téléphone')" :hint="__('Visible uniquement par l’agence.')" />
                <x-input name="website" model="website" :label="__('Site web (facultatif)')" />
                <x-input name="socials" model="socials" :label="__('Réseaux sociaux (facultatif)')" />
                <x-input name="siret" model="siret" :label="__('SIRET / registre du commerce (facultatif)')" />
                <div>
                    <label class="field-label" for="f-logo">{{ __('Logo (facultatif)') }}</label>
                    <div class="flex items-center gap-3">
                        @if($logo && method_exists($logo, 'temporaryUrl'))<img src="{{ $logo->temporaryUrl() }}" class="size-11 rounded-xl object-cover" alt="">
                        @elseif($company->logo_path)<img src="{{ asset('storage/'.$company->logo_path) }}" class="size-11 rounded-xl object-cover" alt="">@endif
                        <input id="f-logo" type="file" wire:model="logo" accept="image/*" class="field !py-2 text-sm">
                    </div>
                    @error('logo')<p class="field-error">{{ $message }}</p>@enderror
                </div>
            </div>
        </section>

        <section class="card p-5 sm:p-6 space-y-4">
            <h3 class="font-semibold">{{ __('Ce que vous recherchez') }}</h3>
            <div>
                <p class="field-label">{{ __('Types de créateurs') }}</p>
                <div class="flex flex-wrap gap-2">
                    @foreach($categories as $c)
                        <label class="chip {{ in_array($c->slug, $creator_types, true) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="creator_types" value="{{ $c->slug }}" class="sr-only"><x-icon :name="$c->icon ?? 'video'" class="size-4" /> {{ $c->t('name') }}</label>
                    @endforeach
                </div>
            </div>
            <div>
                <p class="field-label">{{ __('Vos univers (6 max.)') }}</p>
                <div class="flex flex-wrap gap-1.5">
                    @foreach($allNiches as $n)
                        <label class="chip !py-1.5 !text-xs {{ in_array((string) $n->id, $niches, true) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="niches" value="{{ $n->id }}" class="sr-only">{{ $n->t('name') }}</label>
                    @endforeach
                </div>
                @error('niches')<p class="field-error">{{ $message }}</p>@enderror
            </div>
            <div>
                <label class="field-label" for="f-budget">{{ __('Budget habituel par projet') }}</label>
                <select id="f-budget" wire:model="usual_budget" class="field"><option value="">{{ __('Je ne sais pas encore') }}</option>@foreach(\App\Livewire\Company\ProfileForm::BUDGETS as $b)<option value="{{ $b }}">{{ $b }} {{ config('platform.default_currency') === 'EUR' ? '€' : config('platform.default_currency') }}</option>@endforeach</select>
            </div>
            <div>
                <label class="field-label" for="f-need">{{ __('Votre besoin principal') }}</label>
                <textarea id="f-need" wire:model="main_need" rows="4" class="field" placeholder="{{ __('Ex. : 10 vidéos UGC par mois pour lancer notre nouvelle gamme de soins.') }}"></textarea>
                @error('main_need')<p class="field-error">{{ $message }}</p>@enderror
            </div>
        </section>

        <div class="flex justify-end">
            <button class="btn btn-primary btn-lg" wire:loading.attr="disabled">
                <span wire:loading.remove wire:target="save">{{ $mode === 'onboarding' ? __('Terminer') : __('Enregistrer') }}</span>
                <span wire:loading wire:target="save">{{ __('Enregistrement…') }}</span>
            </button>
        </div>
    </form>
</div>
