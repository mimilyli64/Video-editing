<div class="grid lg:grid-cols-[1fr_400px] gap-6 items-start">
    <article class="space-y-5">
        <a href="{{ route('talent.castings') }}" wire:navigate class="text-sm text-muted hover:text-fg flex items-center gap-1 w-fit"><x-icon name="arrow-left" class="size-4 rtl:rotate-180" /> {{ __('Castings') }}</a>
        <div class="card p-6 sm:p-8">
            <div class="flex items-start justify-between gap-4">
                <div>
                    <p class="text-sm text-muted">{{ $casting->publisherLabel() }}</p>
                    <h2 class="font-display text-2xl sm:text-3xl font-bold mt-1">{{ $casting->title }}</h2>
                </div>
                <div class="ring-score shrink-0" style="--size:64px" x-data="ring({{ $match['score'] }})"><span class="text-sm">{{ $match['score'] }}%</span></div>
            </div>
            @if($match['reasons'])
                <div class="mt-4 flex flex-wrap gap-1.5">@foreach($match['reasons'] as $why)<span class="badge badge-success"><x-icon name="check" class="size-3" /> {{ $why }}</span>@endforeach</div>
            @endif
            <dl class="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
                <div class="rounded-xl bg-surface p-3"><dt class="text-xs text-muted">{{ __('Catégorie') }}</dt><dd class="font-semibold mt-1">{{ $casting->category?->t('name') ?? '—' }}</dd></div>
                <div class="rounded-xl bg-surface p-3"><dt class="text-xs text-muted">{{ __('Budget') }}</dt><dd class="font-semibold mt-1">{{ $casting->budget_max ? ($casting->budget_min ? money($casting->budget_min, $casting->currency).' – ' : '').money($casting->budget_max, $casting->currency) : __('À définir') }}</dd></div>
                <div class="rounded-xl bg-surface p-3"><dt class="text-xs text-muted">{{ __('Date limite') }}</dt><dd class="font-semibold mt-1">{{ $casting->deadline?->translatedFormat('d M Y') ?? '—' }}</dd></div>
                <div class="rounded-xl bg-surface p-3"><dt class="text-xs text-muted">{{ __('Lieu') }}</dt><dd class="font-semibold mt-1">{{ $casting->city ?: __('À distance') }}</dd></div>
            </dl>
            <div class="mt-6 text-muted whitespace-pre-line leading-relaxed">{{ $casting->description }}</div>
            @if($casting->criteria)
                <h3 class="font-semibold mt-6">{{ __('Critères') }}</h3>
                <p class="mt-2 text-muted whitespace-pre-line">{{ $casting->criteria }}</p>
            @endif
            <div class="mt-6 flex flex-wrap gap-1.5">
                @if($casting->niche)<span class="chip">{{ $casting->niche->t('name') }}</span>@endif
                @if($casting->language)<span class="chip"><x-icon name="globe" class="size-3.5" /> {{ $casting->language->t('name') }}</span>@endif
            </div>
        </div>
    </article>

    <aside class="card p-6 lg:sticky lg:top-24 space-y-4">
        @if($application)
            <div class="text-center py-4">
                <span class="size-14 rounded-full bg-emerald-500/15 text-emerald-400 grid place-items-center mx-auto"><x-icon name="check" class="size-7" /></span>
                <h3 class="font-display text-xl font-bold mt-4">{{ __('Candidature envoyée') }}</h3>
                <p class="text-sm text-muted mt-1">{{ $application->created_at->translatedFormat('d M Y') }}</p>
                <span class="badge badge-pro mt-4">{{ __('application.'.$application->status) }}</span>
            </div>
            <p class="text-sm text-muted whitespace-pre-line border-t border-line pt-4">{{ $application->message }}</p>
        @elseif(! $isOpen)
            <p class="text-center text-muted py-6">{{ __('Ce casting est clos.') }}</p>
        @elseif($profile->status !== 'published')
            <p class="text-sm text-muted">{{ __('Vous pourrez postuler dès que votre profil sera publié par l’agence.') }}</p>
            <a href="{{ route('talent.profile') }}" class="btn btn-secondary w-full">{{ __('Compléter mon profil') }}</a>
        @else
            <h3 class="font-display text-xl font-bold">{{ __('Postuler') }}</h3>
            <form wire:submit="apply" class="space-y-4">
                <div>
                    <label class="field-label" for="f-msg">{{ __('Votre message') }}</label>
                    <textarea id="f-msg" wire:model="message" rows="5" class="field" maxlength="1500" placeholder="{{ __('Pourquoi vous ? Votre idée de vidéo, votre expérience sur ce type de produit…') }}"></textarea>
                    @error('message')<p class="field-error">{{ $message }}</p>@enderror
                    <p class="text-xs text-muted mt-1.5">{{ __('Ne partagez pas vos coordonnées : elles seraient masquées automatiquement.') }}</p>
                </div>
                <div x-data="{ mode: 'pick' }">
                    <p class="field-label">{{ __('Vidéo de candidature (30 s max.)') }}</p>
                    <div class="flex rounded-full bg-surface p-1 text-xs w-fit mb-3">
                        <button type="button" @click="mode = 'pick'" :class="mode === 'pick' ? 'bg-surface-strong font-semibold' : 'text-muted'" class="px-3 py-1.5 rounded-full">{{ __('Mes vidéos') }}</button>
                        <button type="button" @click="mode = 'upload'" :class="mode === 'upload' ? 'bg-surface-strong font-semibold' : 'text-muted'" class="px-3 py-1.5 rounded-full">{{ __('Nouvelle vidéo') }}</button>
                    </div>
                    <div x-show="mode === 'pick'" class="grid grid-cols-4 gap-2">
                        @forelse($myVideos as $v)
                            <label class="relative cursor-pointer rounded-xl overflow-hidden aspect-[9/16] bg-surface-strong ring-2 {{ $video_uuid === $v->uuid ? 'ring-[var(--u2)]' : 'ring-transparent' }}">
                                <input type="radio" wire:model.live="video_uuid" value="{{ $v->uuid }}" class="sr-only">
                                @if($v->thumbnail_path)<img src="{{ route('media.thumb', $v->uuid) }}" alt="" class="absolute inset-0 size-full object-cover">@endif
                                @if($v->status === 'pending')<span class="absolute bottom-1 inset-x-1 text-[9px] text-center bg-black/70 rounded">{{ __('en vérif.') }}</span>@endif
                            </label>
                        @empty
                            <p class="col-span-4 text-xs text-muted">{{ __('Aucune vidéo courte. Envoyez-en une nouvelle.') }}</p>
                        @endforelse
                    </div>
                    <div x-show="mode === 'upload'" x-cloak @video-uploaded="$wire.videoUploaded($event.detail.uuid); mode = 'pick'">
                        <x-video-uploader kind="casting" compact />
                    </div>
                </div>
                <button class="btn btn-primary w-full btn-lg" wire:loading.attr="disabled"><x-icon name="send" class="size-4" /> {{ __('Envoyer ma candidature') }}</button>
                <p class="text-[11px] text-muted text-center">{{ __('La marque voit votre profil anonymisé. :agency gère le contact et le contrat.', ['agency' => agency_name()]) }}</p>
            </form>
        @endif
    </aside>
</div>
