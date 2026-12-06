{{-- Carte talent pour entreprise VALIDÉE. $t = TalentPublicResource::resolve() (aucune donnée identifiante) --}}
@props(['t', 'score' => null, 'favAction' => 'toggleFavorite'])
<article x-data="tilt(5)" class="group relative card overflow-hidden card-hover" wire:key="tc-{{ $t['uuid'] }}">
    <a href="{{ route('company.talent', $t['uuid']) }}" wire:navigate class="block" aria-label="{{ $t['name'] }}">
        <div class="relative" x-data="preview">
            @if($t['cover'])
                <div class="video-shell vertical rounded-none watermark">
                    <img src="{{ $t['cover']['thumb'] }}" alt="" loading="lazy" class="absolute inset-0 size-full object-cover transition duration-700 group-hover:scale-105">
                </div>
            @else
                <div class="video-shell vertical rounded-none bg-[#121018]" style="background-image: radial-gradient(110% 60% at 30% 15%, color-mix(in srgb, var(--u1) 26%, transparent), transparent 70%)"><x-icon name="video" class="size-9 absolute inset-0 m-auto text-white/25" /></div>
            @endif
            <div class="absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-t from-black/85 to-transparent pointer-events-none"></div>
            <div class="absolute top-3 start-3 flex flex-wrap gap-1 z-10">
                @if($t['verified'])<span class="badge badge-verified"><x-icon name="badge-check" class="size-3.5" />{{ __('Vérifié') }}</span>@endif
                @if($t['pro'])<span class="badge badge-pro">PRO</span>@endif
            </div>
            @if($score !== null)
                <div class="absolute top-3 end-3 z-10 ring-score" style="--size:50px" x-data="ring({{ $score }})"><span class="text-xs">{{ $score }}%</span></div>
            @endif
            <div class="absolute bottom-3 inset-x-3 z-10 text-white">
                <h3 class="font-semibold text-sm leading-tight line-clamp-2">{{ $t['name'] }}</h3>
                <p class="text-xs text-white/75 mt-1 flex items-center gap-1"><x-icon name="map-pin" class="size-3" />{{ $t['region'] ?: '—' }}</p>
            </div>
            <span class="tilt-glare"></span>
        </div>
    </a>
    <div class="p-3.5 space-y-2">
        <div class="flex flex-wrap gap-1">@foreach(array_slice($t['niches'], 0, 2) as $n)<span class="badge badge-muted">{{ $n['name'] }}</span>@endforeach</div>
        <div class="flex items-center justify-between gap-2 text-sm">
            <span>@if($t['from_price'])<span class="text-muted text-xs">{{ __('dès') }}</span> <strong>{{ $t['from_price'] }}</strong>@endif</span>
            <span class="flex items-center gap-2 text-xs">
                @if($t['rating_count'])<span class="flex items-center gap-0.5 text-amber-300"><x-icon name="star" class="size-3.5 fill-current" />{{ $t['rating'] }}</span>@endif
                @if($t['followers'])<span class="text-muted">{{ $t['followers'] }}</span>@endif
            </span>
        </div>
    </div>
    @if($favAction)
        <button type="button" wire:click="{{ $favAction }}('{{ $t['uuid'] }}')" class="absolute top-3 end-3 z-20 size-9 rounded-full glass grid place-items-center {{ $score !== null ? 'hidden' : '' }}" aria-label="{{ __('Favori') }}">
            <x-icon name="heart" class="size-4 {{ ($t['fav'] ?? false) ? 'fill-[var(--u2)] text-[var(--u2)]' : '' }}" />
        </button>
    @endif
</article>
