{{-- Extrait « Best of » de 5 s (fichier séparé, filigrané) en boucle avec fondu final vers l'inscription. --}}
@props(['clip'])
<div x-data="{ ended: false }" class="video-shell vertical watermark watermark-strong group" data-cursor="video" data-cursor-label="{{ __('Débloquer') }}">
    <video src="{{ $clip['teaser'] }}" @if($clip['poster']) poster="{{ $clip['poster'] }}" @endif muted playsinline preload="none"
           x-intersect:enter="$el.play().catch(()=>{})" x-intersect:leave="$el.pause()"
           @timeupdate="ended = $el.duration && $el.currentTime > $el.duration - 1.2" @ended="$el.currentTime = 0; $el.play()"
           controlslist="nodownload" disablepictureinpicture oncontextmenu="return false"></video>
    <img src="{{ asset('images/logo-white.png') }}" alt="" class="watermark-corner">
    <div class="absolute inset-x-0 bottom-0 z-[6] p-3 bg-gradient-to-t from-black/80 to-transparent">
        <p class="text-xs font-semibold">{{ $clip['category'] }}</p>
        @if($clip['niche'])<p class="text-[11px] text-white/70">{{ $clip['niche'] }}</p>@endif
    </div>
    @php $pending = auth()->check(); @endphp
    <a href="{{ $pending ? (auth()->user()->isCompany() ? route('company.home') : route('home')) : route('register.company') }}" class="absolute inset-0 z-[8] flex flex-col items-center justify-center gap-2 p-4 text-center bg-black/70 backdrop-blur-sm transition-opacity duration-700"
       :class="ended ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'">
        <x-icon name="lock" class="size-6" />
        <span class="text-sm font-semibold leading-snug">{{ __('Découvrez la vidéo complète et le créateur') }}</span>
        @if($pending)
            <span class="text-xs text-white/80">{{ __('Débloquée dès la validation de votre compte') }}</span>
        @else
            <span class="btn btn-primary btn-sm">{{ __('Inscrivez-vous') }} <x-icon name="arrow-right" class="size-4 rtl:rotate-180" /></span>
        @endif
    </a>
</div>
