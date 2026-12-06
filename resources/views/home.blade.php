<x-layouts.app>
    {{-- ═══════════════ HERO « MUR VIVANT » ═══════════════ --}}
    <section x-data="liveWall" class="relative min-h-[100svh] flex items-center overflow-hidden pt-28 pb-16" aria-labelledby="hero-title">
        {{-- Mosaïque de vidéos verticales flottant en profondeur --}}
        <div x-ref="unfold" class="absolute inset-0 -z-10 [perspective:1400px] opacity-70" aria-hidden="true">
            <div x-ref="wall" class="absolute -inset-x-[20%] -top-[30%] h-[170%] grid grid-cols-4 sm:grid-cols-6 lg:grid-cols-7 gap-3 sm:gap-4 [transform-style:preserve-3d] will-change-transform"
                 style="transform: rotateX(18deg) rotateZ(-8deg)">
                @php
                    // Le mur n'utilise de vraies vidéos que lorsqu'il y en a assez pour varier ;
                    // sinon, cartes sobres aux couleurs de la marque (jamais la même image répétée).
                    $tiles = array_merge($ambiance, array_column($bestOf, 'teaser'));
                    $posters = array_values(array_unique(array_filter(array_column($teasers, 'blurred'))));
                    if (count($tiles) < 4) $tiles = [];
                    if (count($posters) < 6) $posters = [];
                    $catNames = collect($counters['categories'])->pluck('name')->all() ?: ['UGC', 'Live', 'Vidéaste', 'Monteur'];
                @endphp
                @for($col = 0; $col < 7; $col++)
                    <div class="flex flex-col gap-3 sm:gap-4 {{ $col >= 4 ? 'hidden sm:flex' : '' }} {{ $col >= 6 ? 'sm:hidden lg:flex' : '' }}"
                         style="animation: wall-drift {{ 60 + ($col % 3) * 18 }}s linear infinite {{ $col % 2 ? 'reverse' : '' }}; transform: translateZ({{ ($col % 3) * 60 }}px)">
                        @for($row = 0; $row < 10; $row++)
                            @php $i = $col * 10 + $row; @endphp
                            <div class="video-shell vertical rounded-2xl shadow-2xl shadow-black/50 shrink-0">
                                @if(count($tiles) && $i % 3 === 0)
                                    <video x-show="!lite" src="{{ $tiles[$i % count($tiles)] }}" muted loop playsinline autoplay preload="none" class="absolute inset-0 size-full object-cover"></video>
                                @endif
                                @if(count($posters) && $i % 2)
                                    <img src="{{ $posters[$i % count($posters)] }}" alt="" loading="lazy" class="absolute inset-0 size-full object-cover">
                                @else
                                    <div class="absolute inset-0 bg-[#121018]" style="background-image: radial-gradient(120% 70% at {{ [20, 80, 50][$i % 3] }}% {{ [15, 30, 85][$i % 3] }}%, color-mix(in srgb, var(--u{{ ($i % 3) + 1 }}) 28%, transparent), transparent 70%)"></div>
                                    <span class="absolute top-3 start-3 size-6 rounded-full border border-white/15 grid place-items-center"><svg viewBox="0 0 24 24" class="size-2.5 fill-white/50 translate-x-px"><path d="M8 5v14l11-7z"/></svg></span>
                                    <span class="absolute bottom-3 start-3 end-3 text-[10px] font-medium text-white/45 leading-tight">{{ $catNames[$i % count($catNames)] }}</span>
                                @endif
                            </div>
                        @endfor
                    </div>
                @endfor
            </div>
            <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_10%,var(--bg)_72%)]"></div>
            <div class="absolute inset-x-0 bottom-0 h-48 bg-gradient-to-t from-[var(--bg)] to-transparent"></div>
        </div>

        <div class="mx-auto max-w-7xl px-4 sm:px-6 w-full">
            <div class="max-w-4xl">
                @if(($counters['verified'] ?: $counters['total']) > 0)
                <a href="{{ route('register.company') }}" x-reveal class="inline-flex items-center gap-2 glass rounded-full ps-1.5 pe-4 py-1.5 text-sm">
                    <span class="badge badge-pro">{{ number_format($counters['verified'] ?: $counters['total'], 0, ',', ' ') }}+</span>
                    <span class="text-muted">{{ __('créateurs vérifiés vous attendent') }}</span>
                    <x-icon name="arrow-right" class="size-4 rtl:rotate-180" />
                </a>
                @endif
                <h1 id="hero-title" x-split data-gradient-words="4,5" class="mt-6 font-display text-[2.6rem] leading-[0.98] sm:text-7xl lg:text-[5.5rem] font-bold">
                    {{ __('Votre équipe vidéo complète, en quelques minutes.') }}
                </h1>
                <p x-reveal="200" class="mt-6 text-lg sm:text-xl text-muted max-w-2xl leading-relaxed">
                    {{ __('UGC, vidéastes, monteurs, influenceurs, animatrices live et scénaristes, vérifiés un par un par :agency. Du script au live shopping.', ['agency' => agency_name()]) }}
                </p>
                <div x-reveal="300" class="mt-8 flex flex-col sm:flex-row gap-3">
                    <a href="{{ route('register.company') }}" class="btn btn-primary btn-lg">{{ __('Je cherche des talents') }} <x-icon name="arrow-right" class="size-5 rtl:rotate-180" /></a>
                    <a href="{{ route('register.talent') }}" class="btn btn-secondary btn-lg">{{ __('Je suis un talent') }}</a>
                </div>

                {{-- Barre de recherche intelligente : « Je cherche un… [catégorie] en [niche] à [ville] » --}}
                <form x-reveal="400" action="{{ route('simulator') }}" method="GET" class="mt-10 glass rounded-3xl sm:rounded-full p-2 flex flex-col sm:flex-row sm:items-center gap-2 max-w-3xl" role="search">
                    <span class="hidden sm:block ps-4 text-sm text-muted whitespace-nowrap">{{ __('Je cherche un…') }}</span>
                    <select name="category" class="field !min-h-11 !rounded-full !bg-transparent !border-0 sm:w-auto flex-1 min-w-0" aria-label="{{ __('Catégorie') }}">
                        <option value="">{{ __('Tous les talents') }}</option>
                        @foreach($categories as $c)<option value="{{ $c->slug }}">{{ $c->t('name') }}</option>@endforeach
                    </select>
                    <span class="hidden sm:block text-sm text-muted">{{ __('en') }}</span>
                    <select name="niche" class="field !min-h-11 !rounded-full !bg-transparent !border-0 sm:w-auto flex-1 min-w-0" aria-label="{{ __('Niche') }}">
                        <option value="">{{ __('toutes niches') }}</option>
                        @foreach($universes as $n)<option value="{{ $n->slug }}">{{ $n->t('name') }}</option>@endforeach
                    </select>
                    <button class="btn btn-primary"><x-icon name="search" class="size-4" /> {{ __('Voir') }}</button>
                </form>
            </div>
        </div>
        <div class="absolute bottom-6 start-1/2 -translate-x-1/2 text-muted text-xs flex flex-col items-center gap-2" aria-hidden="true">
            <span>{{ __('Défiler') }}</span><span class="h-10 w-px bg-gradient-to-b from-[var(--u2)] to-transparent"></span>
        </div>
    </section>

    {{-- ═══════════════ CHIFFRES CLÉS (vrais chiffres de la base) ═══════════════ --}}
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-12">
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
            @php
                $stats = [
                    ['value' => $counters['total'], 'label' => __('créateurs inscrits')],
                    ['value' => $counters['verified'], 'label' => __('vérifiés par l’agence')],
                    ['value' => $counters['videos'], 'label' => __('vidéos au portfolio')],
                    ['value' => count(array_filter($counters['niches'], fn($n) => $n['count'] > 0)), 'label' => __('univers couverts')],
                ];
            @endphp
            @foreach($stats as $i => $s)
                <div x-reveal="{{ $i * 80 }}" class="card p-6">
                    <p class="font-display text-4xl sm:text-5xl font-bold text-gradient" x-data="counter({{ (int) $s['value'] }})" x-text="display">{{ $s['value'] }}</p>
                    <p class="mt-2 text-sm text-muted">{{ $s['label'] }}</p>
                </div>
            @endforeach
        </div>
    </section>

    {{-- ═══════════════ UNIVERS ═══════════════ --}}
    @if($universes->count())
    <section class="py-16 overflow-hidden" aria-labelledby="univers-title">
        <div class="mx-auto max-w-7xl px-4 sm:px-6 flex items-end justify-between gap-6 mb-10">
            <x-section-heading id="univers-title" :eyebrow="__('Les Univers')" :title="__('Entrez dans <span class=\'text-gradient\'>votre monde</span>.')" :subtitle="__('Chaque niche a son ambiance, ses créateurs et ses formats qui cartonnent.')" />
            <a href="{{ route('universes.index') }}" class="btn btn-secondary hidden sm:inline-flex shrink-0">{{ __('Tous les univers') }}</a>
        </div>
        <div class="flex gap-4 overflow-x-auto scrollbar-none px-4 sm:px-6 snap-x snap-mandatory pb-4">
            @foreach($universes as $i => $u)
                @php $count = collect($counters['niches'])->firstWhere('slug', $u->slug)['count'] ?? 0; @endphp
                <a href="{{ route('universes.show', $u) }}" x-reveal="{{ min($i, 6) * 60 }}"
                   @mouseenter="$store.universe.set(['{{ $u->color_primary }}','{{ $u->color_secondary }}','{{ $u->color_accent }}'])" @mouseleave="$store.universe.set(null)"
                   class="snap-start shrink-0 w-56 sm:w-64 video-shell vertical group" data-cursor="video" data-cursor-label="{{ __('Entrer') }}">
                    @if($u->video_path)
                        <video src="{{ asset($u->video_path) }}" @if($u->poster_path) poster="{{ asset($u->poster_path) }}" @endif muted loop playsinline preload="none" x-intersect:enter="$el.play().catch(()=>{})" x-intersect:leave="$el.pause()" class="absolute inset-0"></video>
                    @endif
                    <div class="absolute inset-0 transition-opacity duration-500 {{ $u->video_path ? 'opacity-60 group-hover:opacity-30' : '' }}" style="background: linear-gradient(160deg, {{ $u->color_primary }}, {{ $u->color_secondary }} 55%, {{ $u->color_accent }})"></div>
                    <div class="absolute inset-0 p-5 flex flex-col justify-between">
                        <x-icon :name="$u->icon ?? 'sparkles'" class="size-8 text-white/90" />
                        <div>
                            <p class="text-white/80 text-xs font-medium">{{ $count }} {{ __('créateurs') }}</p>
                            <h3 class="font-display text-2xl font-bold text-white leading-tight">{{ $u->t('name') }}</h3>
                            <p class="mt-1 text-sm text-white/80 line-clamp-2">{{ $u->t('tagline') }}</p>
                        </div>
                    </div>
                </a>
            @endforeach
        </div>
    </section>
    @endif

    {{-- ═══════════════ CATÉGORIES ═══════════════ --}}
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" aria-labelledby="cat-title">
        <x-section-heading id="cat-title" :eyebrow="__('Toutes les compétences')" :title="__('Du scénario au <span class=\'text-gradient\'>live shopping</span>.')" />
        <div class="mt-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
            @foreach($counters['categories'] as $i => $c)
                <a href="{{ route('categories.show', $c['slug']) }}" x-reveal="{{ ($i % 4) * 70 }}" x-data="tilt(5)" class="relative card card-hover p-6 group overflow-hidden">
                    <span class="size-12 rounded-2xl bg-gradient-brand grid place-items-center text-white shadow-lg"><x-icon :name="$c['icon'] ?? 'video'" class="size-6" /></span>
                    <h3 class="mt-5 font-display text-lg font-semibold">{{ $c['name'] }}</h3>
                    <p class="mt-1 text-sm text-muted"><strong class="text-fg" x-data="counter({{ $c['count'] }})" x-text="display">{{ $c['count'] }}</strong> {{ __('profils vérifiés') }}</p>
                    <x-icon name="arrow-right" class="absolute top-6 end-6 size-5 text-muted transition group-hover:translate-x-1 group-hover:text-fg rtl:rotate-180" />
                    <span class="tilt-glare"></span>
                </a>
            @endforeach
        </div>
    </section>

    {{-- ═══════════════ VITRINE « BEST OF » (extraits 5 s filigranés) ═══════════════ --}}
    @if(count($bestOf))
    <section class="py-16 overflow-hidden" aria-labelledby="bestof-title">
        <div class="mx-auto max-w-7xl px-4 sm:px-6 mb-10">
            <x-section-heading id="bestof-title" :eyebrow="__('Best of')" :title="__('Un aperçu de ce qui <span class=\'text-gradient\'>vous attend</span>.')" :subtitle="__('Extraits de 5 secondes. Les vidéos complètes et les profils sont réservés aux marques vérifiées.')" />
        </div>
        <div class="flex gap-4 overflow-x-auto scrollbar-none px-4 sm:px-6 snap-x pb-4">
            @foreach($bestOf as $clip)
                <div class="snap-start shrink-0 w-48 sm:w-60"><x-best-of-clip :clip="$clip" /></div>
            @endforeach
        </div>
    </section>
    @endif

    {{-- ═══════════════ SIMULATEUR OUVERT À TOUS ═══════════════ --}}
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" aria-labelledby="sim-title">
        <div class="card p-6 sm:p-10 relative overflow-hidden">
            <div class="absolute -top-24 -end-24 size-72 rounded-full bg-[var(--u2)] opacity-20 blur-3xl" aria-hidden="true"></div>
            <x-section-heading id="sim-title" :eyebrow="__('Simulateur')" :title="__('Combien de créateurs <span class=\'text-gradient\'>pour vous</span> ?')" :subtitle="__('Choisissez vos critères : le résultat est instantané, sur nos vrais profils.')" />
            <div class="mt-8">
                <livewire:public.simulator :compact="true" />
            </div>
        </div>
    </section>

    {{-- ═══════════════ COMMENT ÇA MARCHE ═══════════════ --}}
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" x-data="{ tab: 'brands' }" aria-labelledby="how-title">
        <x-section-heading id="how-title" :eyebrow="__('Comment ça marche')" :title="__('Simple. Rapide. <span class=\'text-gradient\'>Sécurisé</span>.')" center />
        <div class="mt-8 flex justify-center gap-2" role="tablist">
            <button role="tab" class="chip" :aria-pressed="tab === 'brands'" @click="tab = 'brands'">{{ __('Pour les marques') }}</button>
            <button role="tab" class="chip" :aria-pressed="tab === 'talents'" @click="tab = 'talents'">{{ __('Pour les talents') }}</button>
        </div>
        @php
            $steps = [
                'brands' => [
                    ['icon' => 'building', 'title' => __('Créez votre compte'), 'text' => __('Présentez votre marque. L’agence vérifie votre compte, en général sous 24 h.')],
                    ['icon' => 'wand', 'title' => __('Brief ou Squad Builder'), 'text' => __('Décrivez votre projet : notre matching vous propose les meilleurs profils, scores à l’appui.')],
                    ['icon' => 'rocket', 'title' => __('L’agence s’occupe du reste'), 'text' => __('Devis, contrat, suivi de mission : un seul interlocuteur, zéro risque.')],
                ],
                'talents' => [
                    ['icon' => 'user-plus', 'title' => __('Créez votre profil'), 'text' => __('Catégorie, niches, showreel et packs : 5 étapes guidées depuis votre téléphone.')],
                    ['icon' => 'badge-check', 'title' => __('Faites-vous vérifier'), 'text' => __('L’agence valide votre profil et vos vidéos. Vos coordonnées restent privées.')],
                    ['icon' => 'wallet', 'title' => __('Recevez des missions'), 'text' => __('Castings, demandes de marques, squads : l’agence vous apporte les projets.')],
                ],
            ];
        @endphp
        @foreach($steps as $key => $list)
            <div x-show="tab === '{{ $key }}'" x-transition.opacity.duration.400ms class="mt-10 grid md:grid-cols-3 gap-4" @if($key !== 'brands') x-cloak @endif>
                @foreach($list as $i => $s)
                    <div class="card p-7 relative">
                        <span class="font-display text-6xl font-bold text-gradient opacity-40 absolute top-4 end-6">{{ $i + 1 }}</span>
                        <span class="size-12 rounded-2xl glass grid place-items-center"><x-icon :name="$s['icon']" class="size-6" /></span>
                        <h3 class="mt-6 font-display text-xl font-semibold">{{ $s['title'] }}</h3>
                        <p class="mt-2 text-muted leading-relaxed">{{ $s['text'] }}</p>
                    </div>
                @endforeach
            </div>
        @endforeach
    </section>

    {{-- ═══════════════ SQUAD BUILDER ═══════════════ --}}
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" aria-labelledby="squad-title">
        <div class="grid lg:grid-cols-2 gap-12 items-center">
            <div>
                <x-section-heading id="squad-title" :eyebrow="__('Squad Builder')" :title="__('Toute une équipe <span class=\'text-gradient\'>en un clic</span>.')" :subtitle="__('Choisissez un objectif. La plateforme compose une équipe complète et compatible : scénariste, vidéaste, créateur UGC, monteur, animatrice live. Remplacez qui vous voulez, envoyez à l’agence.')" />
                <a href="{{ route('squad.demo') }}" x-reveal="200" class="btn btn-primary btn-lg mt-8">{{ __('Essayer le Squad Builder') }} <x-icon name="arrow-right" class="size-5 rtl:rotate-180" /></a>
            </div>
            <div class="relative h-[420px]" x-data="{ on: false }" x-intersect.once="on = true" aria-hidden="true">
                <div class="absolute inset-0 m-auto size-36 rounded-full bg-gradient-brand blur-2xl opacity-40"></div>
                <div class="absolute inset-0 m-auto size-32 rounded-full glass grid place-items-center text-center">
                    <div><x-icon name="target" class="size-7 mx-auto" /><p class="text-xs mt-1 font-semibold">{{ __('Votre projet') }}</p></div>
                </div>
                @php $roles = [['pen', __('Scénariste'), 'top-0 start-[calc(50%-4rem)]'], ['camera', __('Vidéaste'), 'top-[30%] end-0'], ['sparkles', __('Créateur UGC'), 'bottom-0 end-[12%]'], ['scissors', __('Monteur'), 'bottom-0 start-[12%]'], ['radio', __('Animatrice live'), 'top-[30%] start-0']]; @endphp
                @foreach($roles as $i => [$icon, $label, $pos])
                    <div class="absolute {{ $pos }} w-32 card p-3 text-center shadow-2xl" x-show="on" x-transition:enter="transition duration-700" x-transition:enter-start="opacity-0 scale-50 rotate-12" style="transition-delay: {{ $i * 180 }}ms">
                        <div class="video-shell aspect-square rounded-xl mb-2" style="background: linear-gradient({{ 120 + $i * 40 }}deg, var(--u1), var(--u2), var(--u3))"><x-icon :name="$icon" class="size-7 absolute inset-0 m-auto text-white" /></div>
                        <p class="text-xs font-semibold">{{ $label }}</p>
                    </div>
                @endforeach
            </div>
        </div>
    </section>

    {{-- ═══════════════ TALENTS À LA UNE (floutés) ═══════════════ --}}
    @if(count($featured) || count($teasers))
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" aria-labelledby="featured-title">
        <div class="flex items-end justify-between gap-6">
            <x-section-heading id="featured-title" :eyebrow="__('Talents à la une')" :title="__('Ils sont prêts. <span class=\'text-gradient\'>Et vous ?</span>')" :subtitle="__('Profils réels, anonymisés. Inscrivez-vous pour découvrir leurs vidéos complètes.')" />
        </div>
        <div class="mt-10 grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3 sm:gap-4">
            @foreach((count($featured) ? $featured : $teasers) as $i => $t)
                <div x-reveal="{{ ($i % 4) * 60 }}"><x-teaser-card :t="$t" /></div>
            @endforeach
        </div>
        <div class="mt-10 text-center">
            <a href="{{ route('register.company') }}" class="btn btn-primary btn-lg">{{ __('Voir tous les créateurs') }} — {{ __('Créer mon compte gratuit') }}</a>
        </div>
    </section>
    @endif

    {{-- ═══════════════ PRIX TRANSPARENTS ═══════════════ --}}
    @if(count($prices))
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" aria-labelledby="prices-title">
        <x-section-heading id="prices-title" :eyebrow="__('Prix transparents')" :title="__('Vous savez tout de suite si c’est <span class=\'text-gradient\'>dans votre budget</span>.')" :subtitle="__('Fourchettes réelles calculées à partir des packs de nos créateurs.')" />
        <div class="mt-10 grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            @foreach($prices as $p)
                <div class="card p-6" x-reveal>
                    <div class="flex items-center gap-3"><x-icon :name="$p['icon'] ?? 'video'" class="size-5 text-muted" /><h3 class="font-semibold">{{ $p['name'] }}</h3></div>
                    <p class="mt-4 font-display text-2xl font-bold">{{ $p['min'] }} <span class="text-muted text-base font-normal">→</span> {{ $p['max'] }}</p>
                    <p class="text-xs text-muted mt-1">{{ __('Prix moyen') }} : {{ $p['avg'] }}</p>
                    <ul class="mt-4 space-y-2 text-sm">
                        @foreach($p['examples'] as $ex)
                            <li class="flex justify-between gap-3 border-t border-line pt-2"><span class="text-muted truncate">{{ $ex['title'] }}</span><strong class="shrink-0">{{ $ex['price'] }}</strong></li>
                        @endforeach
                    </ul>
                </div>
            @endforeach
        </div>
    </section>
    @endif

    {{-- ═══════════════ ÉTUDES DE CAS ═══════════════ --}}
    @if($caseStudies->count())
    <section class="mx-auto max-w-7xl px-4 sm:px-6 py-16" aria-labelledby="cases-title">
        <x-section-heading id="cases-title" :eyebrow="__('Résultats')" :title="__('Des chiffres qui <span class=\'text-gradient\'>parlent</span>.')" />
        <div class="mt-10 grid md:grid-cols-3 gap-4">
            @foreach($caseStudies as $cs)
                <article class="card p-7" x-reveal>
                    @if($cs->metric_value)<p class="font-display text-5xl font-bold text-gradient">{{ $cs->metric_value }}</p>@endif
                    <h3 class="mt-4 font-semibold text-lg">{{ $cs->t('headline') }}</h3>
                    <p class="mt-2 text-sm text-muted">{{ $cs->t('title') }}</p>
                    @if($cs->niche)<span class="badge badge-muted mt-4">{{ $cs->niche->t('name') }}</span>@endif
                </article>
            @endforeach
        </div>
    </section>
    @endif

    {{-- ═══════════════ TÉMOIGNAGES + LOGOS ═══════════════ --}}
    @if($testimonials->count())
    <section class="py-16 overflow-hidden" aria-labelledby="testi-title">
        <div class="mx-auto max-w-7xl px-4 sm:px-6"><x-section-heading id="testi-title" :eyebrow="__('Ils nous font confiance')" :title="__('La parole aux <span class=\'text-gradient\'>marques</span>.')" /></div>
        <div class="mt-10 flex gap-4 overflow-x-auto scrollbar-none px-4 sm:px-6 snap-x pb-4">
            @foreach($testimonials as $t)
                <figure class="snap-start shrink-0 w-80 card p-7">
                    <blockquote class="text-lg leading-relaxed">“{{ $t->t('quote') }}”</blockquote>
                    <figcaption class="mt-6 text-sm"><strong>{{ $t->author }}</strong><span class="text-muted"> · {{ $t->role }}{{ $t->company ? ', '.$t->company : '' }}</span></figcaption>
                </figure>
            @endforeach
        </div>
    </section>
    @endif
    <section class="py-10 border-y border-line overflow-hidden" aria-label="{{ __('Marques partenaires') }}">
        <div class="flex w-max animate-[marquee_40s_linear_infinite] gap-16 items-center opacity-60">
            @php $logoList = $logos->count() ? $logos : collect(range(1, 8))->map(fn($i) => (object) ['name' => __('Votre logo ici'), 'logo_path' => null]); @endphp
            @foreach([1, 2] as $_)
                @foreach($logoList as $l)
                    @if($l->logo_path)<img src="{{ asset($l->logo_path) }}" alt="{{ $l->name }}" class="h-8 w-auto grayscale" loading="lazy">
                    @else<span class="font-display text-xl font-semibold text-muted whitespace-nowrap">{{ $l->name }}</span>@endif
                @endforeach
            @endforeach
        </div>
    </section>

    {{-- ═══════════════ FAQ ═══════════════ --}}
    <section class="mx-auto max-w-3xl px-4 sm:px-6 py-20" aria-labelledby="faq-title">
        <x-section-heading id="faq-title" :title="__('Questions fréquentes')" center />
        @php
            $faq = [
                [__('Pourquoi passer par l’agence ?'), __(':agency vérifie chaque créateur, négocie, sécurise le paiement et suit la mission. Vous avez un seul interlocuteur et zéro risque.', ['agency' => agency_name()])],
                [__('Pourquoi les profils sont-ils anonymes ?'), __('Pour protéger nos talents et garantir un service de qualité : l’agence organise chaque mise en relation, du devis à la livraison.')],
                [__('Combien de temps prend la validation de mon compte ?'), __('En moyenne :delay. Pendant ce temps, vous pouvez déjà faire votre brief et préparer votre shortlist.', ['delay' => \App\Support\Settings::get('validation_delay')])],
                [__('Combien ça coûte ?'), __('L’inscription est gratuite. Chaque créateur affiche ses packs. L’agence vous envoie un devis clair avant toute mission.')],
                [__('Je suis créateur : comment être visible ?'), __('Créez votre profil en 5 étapes, ajoutez votre showreel et vos packs. Après validation, les marques vous découvrent dans leur fil « Pour vous ».')],
            ];
        @endphp
        <div class="mt-10 space-y-3">
            @foreach($faq as [$q, $a])
                <div x-data="{ o: false }" class="card">
                    <button @click="o = !o" class="w-full flex items-center justify-between gap-4 p-5 text-start font-semibold" :aria-expanded="o">
                        {{ $q }} <x-icon name="chevron-down" class="size-5 transition" ::class="o && 'rotate-180'" />
                    </button>
                    <div x-show="o" x-collapse x-cloak><p class="px-5 pb-5 text-muted leading-relaxed">{{ $a }}</p></div>
                </div>
            @endforeach
        </div>
    </section>

    {{-- ═══════════════ CTA FINAL ═══════════════ --}}
    <section class="mx-auto max-w-7xl px-4 sm:px-6 pb-10">
        <div class="relative overflow-hidden rounded-[2rem] p-10 sm:p-16 text-center bg-gradient-brand">
            <div class="grain !absolute !opacity-10" aria-hidden="true"></div>
            <h2 class="relative font-display text-4xl sm:text-6xl font-bold text-white leading-tight">{{ __('Prêt à monter votre squad ?') }}</h2>
            <p class="relative mt-4 text-white/85 text-lg max-w-xl mx-auto">{{ __('Inscription gratuite. Validation rapide. Votre shortlist vous attend.') }}</p>
            <div class="relative mt-8 flex flex-col sm:flex-row gap-3 justify-center">
                <a href="{{ route('register.company') }}" class="btn btn-lg bg-white text-black hover:bg-white/90">{{ __('Je cherche des talents') }}</a>
                <a href="{{ route('register.talent') }}" class="btn btn-lg bg-black/25 text-white border border-white/30 hover:bg-black/40">{{ __('Je suis un talent') }}</a>
            </div>
        </div>
    </section>
</x-layouts.app>
