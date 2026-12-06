{{-- Upload vidéo fractionné et reprenable. Événement émis à la fin : video-uploaded --}}
@props(['kind' => 'portfolio', 'niches' => collect(), 'compact' => false])
@php
    $maxMb = (int) \App\Support\Settings::get('video_max_size_mb', 100);
    $maxDur = (int) \App\Support\Settings::get('video_max_duration', 180);
@endphp
<div x-data="chunkUploader({ initUrl: '{{ route('uploads.init') }}', maxMb: {{ $maxMb }}, maxDuration: {{ $maxDur }}, kind: '{{ $kind }}' })" class="card p-5 sm:p-6 space-y-4">
    <label class="block border-2 border-dashed border-line rounded-2xl p-6 text-center cursor-pointer hover:border-[var(--u2)] transition" :class="file && '!border-[var(--u2)]'">
        <input type="file" x-ref="input" accept="video/mp4,video/quicktime,video/webm,.mp4,.mov,.m4v,.webm" class="sr-only" @change="pick" :disabled="status === 'uploading'">
        <x-icon name="upload" class="size-8 mx-auto text-muted" />
        <p class="mt-2 font-semibold" x-text="file ? file.name : '{{ $kind === 'showreel' ? __('Choisir mon showreel (30 s, vertical)') : __('Choisir une vidéo depuis mon téléphone') }}'"></p>
        <p class="text-xs text-muted mt-1">{{ __('MP4, MOV ou WEBM · :mb Mo max', ['mb' => $maxMb]) }} · {{ in_array($kind, ['showreel', 'casting']) ? __('30 s max') : __(':min min max', ['min' => round($maxDur / 60, 1)]) }}</p>
    </label>

    @unless($compact)
    <div class="grid sm:grid-cols-2 gap-3" x-show="file" x-cloak>
        <div><label class="field-label">{{ __('Titre (facultatif)') }}</label><input x-model="meta.title" class="field" maxlength="120" placeholder="{{ __('Ex. Pub sérum anti-âge') }}"></div>
        <div>
            <label class="field-label">{{ __('Niche') }}</label>
            <select x-model="meta.niche_id" class="field"><option value="">—</option>@foreach($niches as $n)<option value="{{ $n->id }}">{{ $n->t('name') }}</option>@endforeach</select>
        </div>
        <div>
            <label class="field-label">{{ __('Format') }}</label>
            <select x-model="meta.format" class="field"><option value="">—</option>@foreach(\App\Models\Video::FORMATS as $f)<option value="{{ $f }}">{{ __('format.'.$f) }}</option>@endforeach</select>
        </div>
        <label class="flex items-start gap-3 text-sm text-muted sm:col-span-2">
            <input type="checkbox" x-model="meta.promo_consent" class="accent-[var(--u2)] size-4 mt-0.5">
            <span>{{ __('J’accepte que cette vidéo serve à la promotion de la plateforme (extrait de 5 secondes, filigrané, sans mon identité).') }}</span>
        </label>
    </div>
    @endunless

    <div x-show="status === 'uploading' || status === 'paused' || status === 'processing'" x-cloak>
        <div class="h-2 rounded-full bg-surface-strong overflow-hidden"><div class="h-full bg-gradient-brand transition-all duration-300" :style="`width: ${progress}%`"></div></div>
        <p class="text-xs text-muted mt-2" x-text="status === 'processing' ? '{{ __('Traitement en cours…') }}' : (message || progress + ' %')"></p>
    </div>
    <p x-show="message && (status === 'error' || status === 'done')" x-cloak class="text-sm" :class="status === 'error' ? 'text-red-400' : 'text-emerald-400'" x-text="message"></p>

    <div class="flex gap-2" x-show="file && status !== 'done'" x-cloak>
        <button type="button" class="btn btn-primary flex-1" @click="start" :disabled="status === 'uploading' || status === 'processing' || status === 'checking'">
            <x-icon name="upload" class="size-4" /> <span x-text="status === 'error' ? '{{ __('Reprendre l’envoi') }}' : '{{ __('Envoyer la vidéo') }}'"></span>
        </button>
        <button type="button" class="btn btn-secondary" @click="reset" x-show="status !== 'uploading'">{{ __('Annuler') }}</button>
    </div>
    <p class="text-xs text-muted flex items-start gap-2"><x-icon name="shield" class="size-4 shrink-0" /> {{ __('Aucune coordonnée, pseudo, logo de compte ou lien ne doit apparaître à l’écran : chaque vidéo est vérifiée par l’agence avant publication.') }}</p>
</div>
