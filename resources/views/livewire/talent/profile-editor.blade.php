<div class="max-w-3xl">
    @php
        $steps = [1 => __('Catégorie'), 2 => __('Niches'), 3 => __('Infos & réseaux'), 4 => __('Vidéos'), 5 => __('Packs & dispo')];
        $max = $mode === 'wizard' ? $profile->onboarding_step : 5;
    @endphp

    {{-- Progression --}}
    <div class="card p-4 sm:p-5 mb-6">
        <div class="flex items-center justify-between text-sm mb-3">
            <span class="font-semibold">{{ $mode === 'wizard' ? __('Étape :n sur 5', ['n' => $step]) : __('Complétion du profil') }}</span>
            <span class="text-muted">{{ $completion['score'] }} %</span>
        </div>
        <div class="grid grid-cols-5 gap-1.5" role="tablist">
            @foreach($steps as $n => $label)
                <button type="button" wire:click="goTo({{ $n }})" role="tab" @disabled($n > $max) class="text-start group" aria-selected="{{ $step === $n ? 'true' : 'false' }}">
                    <span class="block h-1.5 rounded-full transition {{ $n <= ($mode === 'wizard' ? $step : 5) ? 'bg-gradient-brand' : 'bg-surface-strong' }} {{ $step === $n ? 'ring-2 ring-[var(--u2)]/40' : '' }}"></span>
                    <span class="hidden sm:block text-[11px] mt-2 {{ $step === $n ? 'text-fg font-semibold' : 'text-muted' }}">{{ $label }}</span>
                </button>
            @endforeach
        </div>
    </div>

    @if($profile->status === 'changes_requested' && $profile->admin_message)
        <div class="card p-4 mb-6 !border-amber-400/40 text-sm"><strong>{{ __('Modifications demandées par l’agence :') }}</strong> {{ $profile->admin_message }}</div>
    @endif

    <form wire:submit="saveStep" class="space-y-6">
        {{-- ── 1. Catégorie ── --}}
        @if($step === 1)
            <div>
                <h2 class="font-display text-2xl font-bold">{{ __('Quel est votre métier principal ?') }}</h2>
                <p class="text-muted mt-1">{{ __('Vous pourrez ajouter jusqu’à 3 catégories secondaires.') }}</p>
            </div>
            <div class="grid sm:grid-cols-2 gap-3">
                @foreach($categories as $c)
                    @foreach(collect([$c])->merge($c->children) as $cat)
                        <label class="card card-hover p-4 flex items-center gap-3 cursor-pointer {{ (int) $primary_category_id === $cat->id ? '!border-[var(--u2)] bg-surface-strong' : '' }} {{ $cat->parent_id ? 'sm:ms-6' : '' }}">
                            <input type="radio" wire:model.live="primary_category_id" value="{{ $cat->id }}" class="sr-only">
                            <span class="size-10 rounded-xl {{ (int) $primary_category_id === $cat->id ? 'bg-gradient-brand text-white' : 'bg-surface-strong' }} grid place-items-center shrink-0"><x-icon :name="$cat->icon ?? 'video'" class="size-5" /></span>
                            <span><span class="font-semibold text-sm block">{{ $cat->t('name') }}</span><span class="text-xs text-muted line-clamp-1">{{ $cat->t('description') }}</span></span>
                        </label>
                    @endforeach
                @endforeach
            </div>
            @error('primary_category_id')<p class="field-error">{{ $message }}</p>@enderror
            @if($primary_category_id)
                <div>
                    <p class="field-label">{{ __('Catégories secondaires (facultatif)') }}</p>
                    <div class="flex flex-wrap gap-2">
                        @foreach($categories as $c)
                            @foreach(collect([$c])->merge($c->children) as $cat)
                                @continue($cat->id === (int) $primary_category_id)
                                <label class="chip {{ in_array((string) $cat->id, $secondary, true) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="secondary" value="{{ $cat->id }}" class="sr-only">{{ $cat->t('name') }}</label>
                            @endforeach
                        @endforeach
                    </div>
                    @error('secondary')<p class="field-error">{{ $message }}</p>@enderror
                </div>
            @endif
        @endif

        {{-- ── 2. Niches ── --}}
        @if($step === 2)
            <div>
                <h2 class="font-display text-2xl font-bold">{{ __('Vos spécialités') }}</h2>
                <p class="text-muted mt-1">{{ __('Choisissez jusqu’à 5 niches. Les marques vous trouveront dans ces univers.') }} <strong>{{ count($niches) }}/5</strong></p>
            </div>
            <div class="flex flex-wrap gap-2">
                @foreach($allNiches as $n)
                    @php $on = in_array((string) $n->id, $niches, true); @endphp
                    <label class="chip {{ $on ? 'chip-active' : '' }} {{ ! $on && count($niches) >= 5 ? 'opacity-40 pointer-events-none' : '' }}" style="{{ $on ? 'background: linear-gradient(110deg, '.$n->color_primary.', '.$n->color_secondary.')' : '' }}">
                        <input type="checkbox" wire:model.live="niches" value="{{ $n->id }}" class="sr-only"><x-icon :name="$n->icon ?? 'sparkles'" class="size-3.5" /> {{ $n->t('name') }}
                    </label>
                @endforeach
            </div>
            @error('niches')<p class="field-error">{{ $message }}</p>@enderror
        @endif

        {{-- ── 3. Infos & réseaux ── --}}
        @if($step === 3)
            <div>
                <h2 class="font-display text-2xl font-bold">{{ __('Présentez-vous') }}</h2>
                <p class="text-muted mt-1 flex items-start gap-2 text-sm"><x-icon name="shield" class="size-4 shrink-0 mt-0.5" /> {{ __('Ne mettez ni e-mail, ni téléphone, ni pseudo, ni lien : ils seraient automatiquement masqués. L’agence gère tous les contacts.') }}</p>
            </div>
            <div class="card p-5 space-y-4">
                <div>
                    <label class="field-label" for="bio">{{ __('Bio') }}</label>
                    <textarea id="bio" wire:model.blur="bio" rows="5" class="field" maxlength="1500" placeholder="{{ __('Votre style, vos points forts, les marques avec lesquelles vous avez travaillé (sans liens)…') }}"></textarea>
                    <p class="text-xs text-muted mt-1">{{ mb_strlen($bio) }}/1500</p>
                    @error('bio')<p class="field-error">{{ $message }}</p>@enderror
                </div>
                <div class="grid sm:grid-cols-2 gap-4">
                    <div>
                        <label class="field-label" for="city">{{ __('Ville') }}</label>
                        <select id="city" wire:model="city_id" class="field">
                            <option value="">—</option>
                            @foreach($cities as $country => $list)
                                <optgroup label="{{ $country }}">@foreach($list as $c)<option value="{{ $c->id }}">{{ $c->name }}</option>@endforeach</optgroup>
                            @endforeach
                        </select>
                        <p class="text-xs text-muted mt-1">{{ __('Seule la région est affichée aux marques.') }}</p>
                        @error('city_id')<p class="field-error">{{ $message }}</p>@enderror
                    </div>
                    <div class="grid grid-cols-2 gap-3">
                        <div><label class="field-label">{{ __('Années d’expérience') }}</label><input type="number" min="0" max="60" wire:model="years_experience" class="field"></div>
                        <div><label class="field-label">{{ __('Âge apparent') }}</label><input wire:model="apparent_age" class="field" placeholder="25-30"></div>
                    </div>
                </div>
                <div class="flex flex-wrap gap-4 text-sm">
                    <label class="flex items-center gap-2"><input type="checkbox" wire:model="can_travel" class="accent-[var(--u2)] size-4"> {{ __('Je peux me déplacer') }}</label>
                    <label class="flex items-center gap-2"><input type="checkbox" wire:model="remote" class="accent-[var(--u2)] size-4"> {{ __('Je travaille à distance') }}</label>
                </div>
                <div>
                    <p class="field-label">{{ __('Langues parlées') }}</p>
                    <div class="flex flex-wrap gap-2">
                        @foreach($allLanguages as $l)
                            <label class="chip {{ in_array((string) $l->id, $languages, true) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="languages" value="{{ $l->id }}" class="sr-only">{{ $l->t('name') }}</label>
                        @endforeach
                    </div>
                    @error('languages')<p class="field-error">{{ $message }}</p>@enderror
                </div>
            </div>

            @if(count($attributeFields))
                <div class="card p-5 space-y-4">
                    <h3 class="font-semibold">{{ __('Vos compétences') }}</h3>
                    @foreach($attributeFields as $key => $field)
                        <div>
                            <p class="field-label">{{ __($field['label']) }}</p>
                            @php $options = $field['options'] ?? []; if ($options === 'languages') $options = $allLanguages->mapWithKeys(fn($l) => [$l->code => $l->t('name')])->all(); @endphp
                            @if($field['type'] === 'multi')
                                <div class="flex flex-wrap gap-2">
                                    @foreach($options as $val => $lab)
                                        <label class="chip {{ in_array($val, (array) ($details[$key] ?? []), true) ? 'chip-active' : '' }}"><input type="checkbox" wire:model.live="details.{{ $key }}" value="{{ $val }}" class="sr-only">{{ __($lab) }}</label>
                                    @endforeach
                                </div>
                            @elseif($field['type'] === 'bool')
                                <label class="flex items-center gap-2 text-sm"><input type="checkbox" wire:model="details.{{ $key }}" class="accent-[var(--u2)] size-4"> {{ __('Oui') }}</label>
                            @elseif($field['type'] === 'select')
                                <select wire:model="details.{{ $key }}" class="field">@foreach($options as $val => $lab)<option value="{{ $val }}">{{ __($lab) }}</option>@endforeach</select>
                            @endif
                        </div>
                    @endforeach
                </div>
            @endif

            <div class="card p-5 space-y-4">
                <div class="flex items-center justify-between gap-3">
                    <div>
                        <h3 class="font-semibold">{{ __('Vos réseaux sociaux') }} @unless($isInfluencer)<span class="text-muted font-normal text-sm">({{ __('facultatif') }})</span>@endunless</h3>
                        <p class="text-xs text-muted mt-1 flex items-center gap-1"><x-icon name="eye-off" class="size-3.5" /> {{ __('Liens et pseudos visibles uniquement par l’agence, pour vérification. Les marques voient seulement vos statistiques arrondies.') }}</p>
                    </div>
                    <button type="button" wire:click="addSocial" class="btn btn-secondary btn-sm shrink-0"><x-icon name="plus" class="size-4" /></button>
                </div>
                @foreach($socials as $i => $s)
                    <div class="grid grid-cols-2 sm:grid-cols-[140px_1fr_1fr_120px_auto] gap-2 items-start" wire:key="social-{{ $i }}">
                        <select wire:model="socials.{{ $i }}.network" class="field">@foreach(\App\Models\SocialAccount::NETWORKS as $net)<option value="{{ $net }}">{{ ucfirst($net) }}</option>@endforeach</select>
                        <input wire:model="socials.{{ $i }}.handle" class="field" placeholder="@pseudo">
                        <input wire:model="socials.{{ $i }}.url" class="field" placeholder="https://…">
                        <input type="number" wire:model="socials.{{ $i }}.followers" class="field" placeholder="{{ __('Abonnés') }}">
                        <button type="button" wire:click="removeSocial({{ $i }})" class="btn btn-ghost btn-sm" aria-label="{{ __('Supprimer') }}"><x-icon name="trash" class="size-4" /></button>
                        @error("socials.$i.url")<p class="field-error col-span-full">{{ $message }}</p>@enderror
                    </div>
                @endforeach
                @if($isInfluencer)
                    <div class="grid sm:grid-cols-4 gap-3 pt-2 border-t border-line">
                        <div><label class="field-label">{{ __('Engagement (%)') }}</label><input type="number" step="0.1" wire:model="engagement_rate" class="field"></div>
                        <div><label class="field-label">{{ __('Pays principal') }}</label><input wire:model="audience.top_country" class="field" placeholder="France"></div>
                        <div><label class="field-label">{{ __('Âge principal') }}</label><input wire:model="audience.age" class="field" placeholder="18-24"></div>
                        <div><label class="field-label">{{ __('% femmes') }}</label><input type="number" min="0" max="100" wire:model="audience.female" class="field"></div>
                    </div>
                @endif
            </div>
        @endif

        {{-- ── 4. Vidéos ── --}}
        @if($step === 4)
            <div>
                <h2 class="font-display text-2xl font-bold">{{ __('Votre showreel et votre portfolio') }}</h2>
                <p class="text-muted mt-1">{{ __('Commencez par un showreel vertical de 30 secondes : c’est la première chose que voient les marques.') }}</p>
            </div>
            <div class="grid lg:grid-cols-2 gap-4" wire:ignore>
                <div><p class="field-label">{{ __('Showreel (30 s)') }}</p><x-video-uploader kind="showreel" :niches="$allNiches" /></div>
                <div><p class="field-label">{{ __('Vidéo de portfolio') }}</p><x-video-uploader kind="portfolio" :niches="$allNiches" /></div>
            </div>
            <x-talent-video-grid :videos="$videos" />
            @error('videos')<p class="field-error">{{ $message }}</p>@enderror
        @endif

        {{-- ── 5. Packs & disponibilités ── --}}
        @if($step === 5)
            <div>
                <h2 class="font-display text-2xl font-bold">{{ __('Vos packs et vos disponibilités') }}</h2>
                <p class="text-muted mt-1">{{ __('Jusqu’à 4 offres claires, avec prix, délai et révisions inclus.') }}</p>
            </div>
            <div class="grid sm:grid-cols-2 gap-3">
                @foreach($packs as $i => $pk)
                    <div class="card p-4 space-y-3" wire:key="pack-{{ $i }}">
                        <div class="flex items-center justify-between"><span class="badge badge-muted">{{ __('Pack') }} {{ $i + 1 }}</span><button type="button" wire:click="removePack({{ $i }})" class="text-muted hover:text-red-400" aria-label="{{ __('Supprimer') }}"><x-icon name="trash" class="size-4" /></button></div>
                        <input wire:model="packs.{{ $i }}.title" class="field" placeholder="{{ __('Ex. 1 vidéo UGC de 30 s') }}">
                        @error("packs.$i.title")<p class="field-error">{{ $message }}</p>@enderror
                        <textarea wire:model="packs.{{ $i }}.description" rows="2" class="field" placeholder="{{ __('Ce qui est inclus…') }}"></textarea>
                        <div class="grid grid-cols-[1fr_90px] gap-2">
                            <input type="number" step="1" wire:model="packs.{{ $i }}.price" class="field" placeholder="{{ __('Prix') }}">
                            <select wire:model="packs.{{ $i }}.currency" class="field">@foreach(config('platform.currencies') as $code => $sym)<option value="{{ $code }}">{{ $code }}</option>@endforeach</select>
                        </div>
                        @error("packs.$i.price")<p class="field-error">{{ $message }}</p>@enderror
                        <div class="grid grid-cols-2 gap-2">
                            <div><label class="text-xs text-muted">{{ __('Délai (jours)') }}</label><input type="number" wire:model="packs.{{ $i }}.delivery_days" class="field"></div>
                            <div><label class="text-xs text-muted">{{ __('Révisions') }}</label><input type="number" wire:model="packs.{{ $i }}.revisions" class="field"></div>
                        </div>
                    </div>
                @endforeach
                @if(count($packs) < 4)
                    <button type="button" wire:click="addPack" class="card card-hover p-6 grid place-items-center text-muted min-h-40 border-dashed"><span class="text-center"><x-icon name="plus" class="size-7 mx-auto" /><span class="text-sm mt-2 block">{{ __('Ajouter un pack') }}</span></span></button>
                @endif
            </div>
            @error('packs')<p class="field-error">{{ $message }}</p>@enderror

            <div class="card p-5 space-y-3">
                <h3 class="font-semibold">{{ __('Disponibilité') }}</h3>
                <div class="flex flex-wrap gap-2">
                    @foreach(['available' => __('Disponible'), 'busy' => __('Occupé'), 'from' => __('Disponible à partir du…')] as $val => $lab)
                        <label class="chip {{ $availability === $val ? 'chip-active' : '' }}"><input type="radio" wire:model.live="availability" value="{{ $val }}" class="sr-only">{{ $lab }}</label>
                    @endforeach
                </div>
                @if($availability === 'from')<input type="date" wire:model="available_from" class="field max-w-xs">@endif
                @error('available_from')<p class="field-error">{{ $message }}</p>@enderror
                <p class="text-xs text-muted">{{ __('Vous pourrez bloquer des jours précis dans « Disponibilités ».') }}</p>
            </div>
            @error('submit')<p class="field-error text-base">{{ $message }}</p>@enderror
        @endif

        {{-- Navigation --}}
        <div class="flex items-center gap-3 pt-2 sticky bottom-20 lg:bottom-4 z-20">
            @if($step > 1)
                <button type="button" wire:click="goTo({{ $step - 1 }})" class="btn btn-secondary btn-lg"><x-icon name="arrow-left" class="size-5 rtl:rotate-180" /></button>
            @endif
            @if($step === 4)
                <button type="button" wire:click="{{ $mode === 'wizard' ? 'nextFromVideos' : 'goTo(5)' }}" class="btn btn-primary btn-lg flex-1">{{ __('Continuer') }} <x-icon name="arrow-right" class="size-5 rtl:rotate-180" /></button>
            @else
                <button type="submit" class="btn btn-primary btn-lg flex-1" wire:loading.attr="disabled">
                    <span wire:loading.remove wire:target="saveStep">{{ $mode === 'wizard' ? ($step === 5 ? __('Envoyer mon profil à l’agence') : __('Continuer')) : __('Enregistrer') }}</span>
                    <span wire:loading wire:target="saveStep">{{ __('Enregistrement…') }}</span>
                </button>
            @endif
        </div>
    </form>

    @if(count($completion['tips']) && $mode === 'edit')
        <div class="card p-5 mt-8">
            <h3 class="font-semibold mb-3">{{ __('Pour atteindre 100 %') }}</h3>
            <ul class="space-y-2 text-sm text-muted">@foreach($completion['tips'] as $tip)<li class="flex gap-2"><x-icon name="sparkles" class="size-4 shrink-0 text-[var(--u2)]" />{{ $tip }}</li>@endforeach</ul>
        </div>
    @endif
</div>
