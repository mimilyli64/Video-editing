<div @if($hasProcessing) wire:poll.5s @endif>
    <div class="grid lg:grid-cols-2 gap-4" wire:ignore>
        <div><p class="field-label">{{ __('Showreel (30 s, vertical)') }}</p><x-video-uploader kind="showreel" :niches="$niches" /></div>
        <div><p class="field-label">{{ __('Ajouter au portfolio') }} ({{ $videos->where('kind', 'portfolio')->count() }}/{{ $max }})</p><x-video-uploader kind="portfolio" :niches="$niches" /></div>
    </div>
    <h2 class="font-display text-xl font-bold mt-10 mb-4">{{ __('Mes vidéos') }}</h2>
    @if($videos->isEmpty())
        <div class="card p-10 text-center text-muted"><x-icon name="video" class="size-10 mx-auto mb-3" />{{ __('Aucune vidéo pour le moment.') }}</div>
    @else
        <x-talent-video-grid :videos="$videos" />
        <div class="card p-5 mt-6">
            <h3 class="font-semibold mb-3">{{ __('Accord pour la vitrine') }}</h3>
            <p class="text-sm text-muted mb-4">{{ __('Les vidéos autorisées peuvent être utilisées par l’agence en extrait de 5 secondes, filigrané et anonyme, pour promouvoir la plateforme.') }}</p>
            <div class="space-y-2">
                @foreach($videos as $v)
                    <label class="flex items-center justify-between gap-3 p-3 rounded-xl bg-surface text-sm">
                        <span class="truncate">{{ $v->title ?: __('Vidéo').' '.$loop->iteration }}</span>
                        <input type="checkbox" @checked($v->promo_consent) wire:click="toggleConsent('{{ $v->uuid }}')" class="accent-[var(--u2)] size-5">
                    </label>
                @endforeach
            </div>
        </div>
    @endif
</div>
