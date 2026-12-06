{{-- Carte créateur FLOUTÉE (visiteurs / entreprises non validées). $t = TalentTeaserResource::resolve() --}}
@props(['t', 'score' => null])
<article x-data="tilt(6)" class="group relative card overflow-hidden card-hover">
    <div class="video-shell vertical rounded-none rounded-t-[var(--radius-card)]">
        @if($t['blurred'])
            <img src="{{ $t['blurred'] }}" alt="" loading="lazy" class="absolute inset-0 size-full object-cover scale-110">
        @else
            <div class="absolute inset-0 bg-gradient-to-br from-[var(--u1)]/40 via-[var(--u2)]/25 to-[var(--u3)]/30"></div>
            <div class="absolute inset-0 grid place-items-center opacity-30"><x-icon :name="$t['category_icon'] ?? 'video'" class="size-16" /></div>
        @endif
        <div class="locked-overlay">
            <span class="size-11 rounded-full glass grid place-items-center"><x-icon name="lock" class="size-5" /></span>
            <span class="text-xs font-medium text-white/90">{{ __('Réservé aux marques vérifiées') }}</span>
        </div>
        @if($score !== null)
            <div class="absolute top-3 end-3 z-10 ring-score" style="--size:52px" x-data="ring({{ $score }})"><span class="text-xs">{{ $score }}%</span></div>
        @endif
        @if($t['verified'])
            <span class="absolute top-3 start-3 z-10 badge badge-verified"><x-icon name="badge-check" class="size-3.5" /> {{ __('Vérifié') }}</span>
        @endif
        <span class="tilt-glare"></span>
    </div>
    <div class="p-4 space-y-2">
        <div class="flex items-center justify-between gap-2">
            <h3 class="font-semibold text-sm truncate">{{ $t['category'] }}</h3>
            @if($t['rating'])
                <span class="text-xs flex items-center gap-1 text-amber-300"><x-icon name="star" class="size-3.5 fill-current" />{{ $t['rating'] }}</span>
            @endif
        </div>
        <div class="flex flex-wrap gap-1">
            @foreach($t['niches'] as $n)
                <span class="badge badge-muted">{{ $n }}</span>
            @endforeach
        </div>
        <div class="flex items-center justify-between text-xs text-muted pt-1">
            <span class="flex items-center gap-1 truncate"><x-icon name="map-pin" class="size-3.5" />{{ $t['region'] ?: '—' }}</span>
            @if($t['followers'])<span>{{ $t['followers'] }}</span>@endif
        </div>
        @if($t['from_price'])
            <p class="text-sm"><span class="text-muted">{{ __('à partir de') }}</span> <strong>{{ $t['from_price'] }}</strong></p>
        @endif
    </div>
</article>
