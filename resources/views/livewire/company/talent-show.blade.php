<div class="max-w-6xl">
    <a href="{{ url()->previous() !== url()->current() ? url()->previous() : route('company.explore') }}" class="inline-flex items-center gap-1 text-sm text-muted hover:text-fg mb-4"><x-icon name="arrow-left" class="size-4 rtl:rotate-180" /> {{ __('Retour') }}</a>
    <div class="grid lg:grid-cols-[360px_1fr] gap-6">
        {{-- Showreel + actions --}}
        <div class="space-y-4 lg:sticky lg:top-24 h-fit">
            @php $reel = collect($t['videos'])->firstWhere('kind', 'showreel') ?? $t['cover']; @endphp
            @if($reel)
                <x-video-player :play="$reel['play']" :thumb="$reel['thumb']" :autoplay="true" />
            @else
                <div class="video-shell vertical grid place-items-center text-center p-6 bg-[#121018]" style="background-image: radial-gradient(120% 70% at 30% 20%, color-mix(in srgb, var(--u1) 30%, transparent), transparent 70%)">
                    <div><x-icon name="video" class="size-8 mx-auto text-white/40" /><p class="mt-3 text-sm text-white/60">{{ __('Showreel bientôt disponible') }}</p></div>
                </div>
            @endif
            <div class="grid grid-cols-2 gap-2">
                <button wire:click="toggleFavorite" class="btn btn-secondary"><x-icon name="heart" class="size-4 {{ $isFav ? 'fill-[var(--u2)] text-[var(--u2)]' : '' }}" /> {{ $isFav ? __('Favori') : __('Favori') }}</button>
                <button wire:click="addToSquad" class="btn btn-secondary"><x-icon name="users" class="size-4" /> {{ __('Ma squad') }}</button>
            </div>
            <button wire:click="$set('showRequest', true)" class="btn btn-primary btn-lg w-full"><x-icon name="sparkles" class="size-5" /> {{ __('Je veux ce créateur') }}</button>
            <p class="text-xs text-muted text-center flex items-center justify-center gap-1"><x-icon name="shield-check" class="size-3.5" /> {{ __('Contact, devis et mission via :agency', ['agency' => agency_name()]) }}</p>
        </div>

        <div class="space-y-6 min-w-0">
            <div>
                <div class="flex flex-wrap items-center gap-2">
                    @if($t['verified'])<span class="badge badge-verified"><x-icon name="badge-check" class="size-3.5" /> {{ __('Vérifié par :agency', ['agency' => agency_name()]) }}</span>@endif
                    @if($t['pro'])<span class="badge badge-pro">PRO</span>@endif
                    @if($t['available_week'])<span class="badge badge-success">{{ __('Disponible cette semaine') }}</span>@endif
                </div>
                <h2 class="mt-3 font-display text-3xl sm:text-4xl font-bold">{{ $t['name'] }}</h2>
                <p class="mt-2 text-muted flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
                    <span class="flex items-center gap-1"><x-icon name="map-pin" class="size-4" />{{ $t['region'] }}</span>
                    @if($t['languages'])<span class="flex items-center gap-1"><x-icon name="globe" class="size-4" />{{ implode(', ', $t['languages']) }}</span>@endif
                    @if($t['years_experience'])<span>{{ trans_choice(':n an d’expérience|:n ans d’expérience', $t['years_experience'], ['n' => $t['years_experience']]) }}</span>@endif
                    @if($t['can_travel'])<span>{{ __('Se déplace') }}</span>@endif
                    @if($t['remote'])<span>{{ __('À distance') }}</span>@endif
                </p>
                <div class="mt-4 flex flex-wrap gap-1.5">@foreach($t['niches'] as $n)<span class="badge badge-muted">{{ $n['name'] }}</span>@endforeach @foreach($t['categories'] as $c)<span class="badge badge-muted">{{ $c }}</span>@endforeach</div>
            </div>

            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div class="card p-4"><p class="text-xs text-muted">{{ __('Note') }}</p><p class="font-display text-2xl font-bold flex items-center gap-1">{{ $t['rating_count'] ? $t['rating'] : '—' }} <x-icon name="star" class="size-4 text-amber-300 fill-current" /></p><p class="text-xs text-muted">{{ trans_choice(':n avis|:n avis', $t['rating_count'], ['n' => $t['rating_count']]) }}</p></div>
                <div class="card p-4"><p class="text-xs text-muted">{{ __('Fiabilité') }}</p><p class="font-display text-2xl font-bold">{{ $t['reliability'] }}%</p><p class="text-xs text-muted">{{ __('Réponse') }} {{ $t['response_rate'] }}%</p></div>
                <div class="card p-4"><p class="text-xs text-muted">{{ __('Missions') }}</p><p class="font-display text-2xl font-bold">{{ $t['missions_completed'] }}</p><p class="text-xs text-muted">{{ __('terminées') }}</p></div>
                <div class="card p-4"><p class="text-xs text-muted">{{ __('À partir de') }}</p><p class="font-display text-2xl font-bold">{{ $t['from_price'] ?? '—' }}</p></div>
            </div>

            @if($t['bio'])<div class="card p-6"><h3 class="font-semibold mb-2">{{ __('Présentation') }}</h3><p class="text-muted leading-relaxed whitespace-pre-line">{{ $t['bio'] }}</p></div>@endif

            @if($t['networks'] || $t['engagement_rate'])
                <div class="card p-6">
                    <h3 class="font-semibold mb-3">{{ __('Audience') }} @if($t['tier'])<span class="badge badge-pro ms-2">{{ __('tier.'.$t['tier']) }}</span>@endif</h3>
                    <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                        @foreach($t['networks'] as $n)<div class="rounded-xl bg-surface p-3"><p class="text-xs text-muted capitalize">{{ $n['network'] }}</p><p class="font-display text-xl font-bold">{{ $n['followers'] }}</p></div>@endforeach
                        @if($t['engagement_rate'])<div class="rounded-xl bg-surface p-3"><p class="text-xs text-muted">{{ __('Engagement') }}</p><p class="font-display text-xl font-bold">{{ $t['engagement_rate'] }} %</p></div>@endif
                    </div>
                    @if($t['audience'])<p class="text-xs text-muted mt-3">{{ collect($t['audience'])->map(fn($v, $k) => __('audience.'.$k).' : '.$v.($k === 'female' ? ' %' : ''))->implode(' · ') }}</p>@endif
                    <p class="text-xs text-muted mt-2 flex items-center gap-1"><x-icon name="shield" class="size-3.5" /> {{ __('Comptes vérifiés par l’agence. Noms de comptes non communiqués.') }}</p>
                </div>
            @endif

            @if($t['details'])
                <div class="card p-6">
                    <h3 class="font-semibold mb-3">{{ __('Compétences') }}</h3>
                    @php $fields = collect(config('talent_attributes'))->collapse(); @endphp
                    <dl class="space-y-3 text-sm">
                        @foreach($t['details'] as $key => $val)
                            @php $f = $fields[$key] ?? null; $opts = is_array($f['options'] ?? null) ? $f['options'] : []; @endphp
                            <div><dt class="text-muted text-xs mb-1">{{ __($f['label'] ?? $key) }}</dt>
                                <dd class="flex flex-wrap gap-1.5">
                                    @if(is_array($val))@foreach($val as $v)<span class="badge badge-muted">{{ __($opts[$v] ?? strtoupper($v)) }}</span>@endforeach
                                    @elseif(is_bool($val) || $val === '1' || $val === 1)<span class="badge badge-success">{{ __('Oui') }}</span>
                                    @else<span class="badge badge-muted">{{ __($opts[$val] ?? $val) }}</span>@endif
                                </dd></div>
                        @endforeach
                    </dl>
                </div>
            @endif

            {{-- Portfolio --}}
            <div>
                <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
                    <h3 class="font-display text-xl font-bold">{{ __('Portfolio') }} <span class="text-muted text-base font-normal">({{ count($t['videos']) }})</span></h3>
                    <div class="flex gap-2">
                        @if($videoNiches->count() > 1)<select wire:model.live="nicheFilter" class="field !w-auto !min-h-10 text-sm"><option value="">{{ __('Toutes niches') }}</option>@foreach($videoNiches as $slug => $name)<option value="{{ $slug }}">{{ $name }}</option>@endforeach</select>@endif
                        @if($videoFormats->count() > 1)<select wire:model.live="formatFilter" class="field !w-auto !min-h-10 text-sm"><option value="">{{ __('Tous formats') }}</option>@foreach($videoFormats as $f)<option value="{{ $f }}">{{ __('format.'.$f) }}</option>@endforeach</select>@endif
                    </div>
                </div>
                <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                    @forelse($videos as $v)
                        <div wire:key="pv-{{ $v['uuid'] }}">
                            <x-video-player :play="$v['play']" :thumb="$v['thumb']" />
                            <p class="text-xs mt-1.5 truncate text-muted">{{ $v['title'] ?: ($v['format'] ? __('format.'.$v['format']) : '') }}</p>
                        </div>
                    @empty
                        <p class="text-sm text-muted col-span-full">{{ __('Aucune vidéo pour ces critères.') }}</p>
                    @endforelse
                </div>
            </div>

            {{-- Packs --}}
            @if($t['packs'])
                <div>
                    <h3 class="font-display text-xl font-bold mb-4">{{ __('Packs') }}</h3>
                    <div class="grid sm:grid-cols-2 gap-3">
                        @foreach($t['packs'] as $pk)
                            <div class="card card-hover p-5 flex flex-col">
                                <p class="font-semibold">{{ $pk['title'] }}</p>
                                @if($pk['description'])<p class="text-sm text-muted mt-1 flex-1">{{ $pk['description'] }}</p>@endif
                                <p class="font-display text-3xl font-bold mt-4 text-gradient">{{ $pk['price'] }}</p>
                                <p class="text-xs text-muted mt-1">{{ trans_choice('Livré en :n jour|Livré en :n jours', $pk['delivery_days'], ['n' => $pk['delivery_days']]) }} · {{ trans_choice(':n révision incluse|:n révisions incluses', $pk['revisions'], ['n' => $pk['revisions']]) }}</p>
                                <button wire:click="$set('pack', {{ $pk['id'] }}); $set('showRequest', true)" class="btn btn-secondary btn-sm mt-4">{{ __('Demander ce pack') }}</button>
                            </div>
                        @endforeach
                    </div>
                </div>
            @endif

            {{-- Disponibilités --}}
            <div class="card p-6">
                <h3 class="font-semibold mb-2">{{ __('Disponibilité') }}</h3>
                <p class="text-sm">{{ ['available' => __('Disponible'), 'busy' => __('Occupé pour le moment'), 'from' => __('Disponible à partir du :date', ['date' => $t['available_from'] ? \Carbon\Carbon::parse($t['available_from'])->translatedFormat('d F Y') : ''])][$t['availability']] }}</p>
                @if($t['unavailable_days'])<p class="text-xs text-muted mt-2">{{ __('Jours indisponibles à venir :') }} {{ collect($t['unavailable_days'])->take(10)->map(fn($d) => \Carbon\Carbon::parse($d)->translatedFormat('d M'))->implode(', ') }}</p>@endif
            </div>

            {{-- Avis --}}
            <div>
                <h3 class="font-display text-xl font-bold mb-4">{{ __('Avis') }}</h3>
                <div class="space-y-3">
                    @forelse($t['reviews'] as $r)
                        <div class="card p-5"><div class="flex items-center justify-between"><span class="flex text-amber-300">@for($i = 1; $i <= 5; $i++)<x-icon name="star" class="size-4 {{ $i <= $r['rating'] ? 'fill-current' : 'opacity-30' }}" />@endfor</span><span class="text-xs text-muted">{{ $r['sector'] }} · {{ \Carbon\Carbon::parse($r['date'])->translatedFormat('M Y') }}</span></div>@if($r['comment'])<p class="mt-2 text-sm text-muted">{{ $r['comment'] }}</p>@endif</div>
                    @empty
                        <p class="text-sm text-muted">{{ __('Pas encore d’avis. Les avis sont laissés uniquement après une mission réalisée via l’agence.') }}</p>
                    @endforelse
                </div>
            </div>
        </div>
    </div>

    {{-- Modale « Je veux ce créateur » --}}
    <div x-data x-show="$wire.showRequest" x-cloak x-transition.opacity class="fixed inset-0 z-50 bg-black/70 grid place-items-end sm:place-items-center p-0 sm:p-6" @keydown.escape.window="$wire.showRequest = false">
        <form wire:submit="sendRequest" @click.outside="$wire.showRequest = false" class="glass w-full sm:max-w-lg rounded-t-3xl sm:rounded-3xl p-6 space-y-4 !bg-[var(--color-ink-900)]">
            <h3 class="font-display text-2xl font-bold">{{ __('Je veux ce créateur') }}</h3>
            <p class="text-sm text-muted">{{ __('Votre demande part à :agency, qui vérifie la disponibilité, vous envoie un devis et organise la mission.', ['agency' => agency_name()]) }}</p>
            @if($t['packs'])
                <div><label class="field-label">{{ __('Pack souhaité') }}</label><select wire:model="pack" class="field"><option value="">{{ __('À définir avec l’agence') }}</option>@foreach($t['packs'] as $pk)<option value="{{ $pk['id'] }}">{{ $pk['title'] }} — {{ $pk['price'] }}</option>@endforeach</select></div>
            @endif
            <div><label class="field-label">{{ __('Votre projet (facultatif)') }}</label><textarea wire:model="message" rows="4" class="field" placeholder="{{ __('Produit, nombre de vidéos, date souhaitée…') }}"></textarea></div>
            @error('request')<p class="field-error">{{ $message }}</p>@enderror
            @if($remaining !== null)<p class="text-xs text-muted">{{ trans_choice(':n demande restante ce mois-ci|:n demandes restantes ce mois-ci', $remaining, ['n' => $remaining]) }}</p>@endif
            <div class="flex gap-2"><button type="button" @click="$wire.showRequest = false" class="btn btn-secondary">{{ __('Annuler') }}</button><button class="btn btn-primary flex-1">{{ __('Envoyer à l’agence') }}</button></div>
        </form>
    </div>
</div>
