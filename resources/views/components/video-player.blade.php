{{--
    Lecteur vidéo protégé. AUCUNE URL de fichier dans le HTML : le lecteur demande une URL signée
    (valable quelques minutes) au moment de la lecture. Pas de téléchargement, pas de clic droit,
    filigrane en surimpression.
    $video : App\Models\Video   ou   $play/$thumb : URLs issues de TalentPublicResource
--}}
@props(['video' => null, 'play' => null, 'thumb' => null, 'autoplay' => false, 'muted' => true, 'loop' => true, 'controls' => true, 'light' => false])
@php
    $play ??= $video ? route('videos.play', $video->uuid) : null;
    $thumb ??= ($video && $video->thumbnail_path) ? route('media.thumb', $video->uuid) : null;
    if ($light && $play) $play .= '?v=light';
@endphp
<div x-data="protectedPlayer({ src: @js($play), autoplay: @js($autoplay), muted: @js($muted), loop: @js($loop) })"
     {{ $attributes->merge(['class' => 'video-shell vertical watermark select-none group']) }} data-cursor="video">
    <video x-ref="video" playsinline preload="none" @if($thumb) poster="{{ $thumb }}" @endif
           controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture disableremoteplayback
           @if($controls) :controls="playing" @endif oncontextmenu="return false"
           class="absolute inset-0 size-full object-cover"></video>
    <img src="{{ asset('images/logo-white.png') }}" alt="" class="watermark-corner" draggable="false">
    <button type="button" x-show="!playing" @click="play()" class="absolute inset-0 z-[7] grid place-items-center bg-black/10 hover:bg-black/0 transition" aria-label="{{ __('Lire la vidéo') }}">
        <span class="size-14 rounded-full glass grid place-items-center transition group-hover:scale-110">
            <x-icon name="play" class="size-6 translate-x-0.5 fill-current" x-show="!loading" />
            <span x-show="loading" x-cloak class="size-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
        </span>
    </button>
    <button type="button" x-show="playing" x-cloak @click="toggleSound()" class="absolute top-3 end-3 z-[8] size-9 rounded-full glass grid place-items-center" aria-label="{{ __('Son') }}">
        <x-icon name="volume" class="size-4" />
    </button>
    <p x-show="error" x-cloak class="absolute inset-x-3 bottom-3 z-[8] text-xs bg-black/70 rounded-lg p-2">{{ __('Vidéo indisponible pour le moment.') }}</p>
</div>
