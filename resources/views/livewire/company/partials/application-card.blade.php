<article draggable="true" wire:key="app-{{ $a['id'] }}" x-data="{ open: false }"
         @dragstart="dragging = {{ $a['id'] }}; $el.classList.add('opacity-50')" @dragend="dragging = null; $el.classList.remove('opacity-50')"
         class="card p-3 cursor-grab active:cursor-grabbing">
    <div class="flex items-center gap-3">
        <span class="size-11 rounded-xl overflow-hidden bg-surface-strong shrink-0">@if($a['t']['cover'])<img src="{{ $a['t']['cover']['thumb'] }}" alt="" class="size-full object-cover" draggable="false">@endif</span>
        <div class="min-w-0 flex-1">
            <a href="{{ route('company.talent', $a['t']['uuid']) }}" wire:navigate class="block font-semibold text-sm truncate hover:underline">{{ $a['t']['name'] }}</a>
            <p class="text-xs text-muted flex items-center gap-2">
                @if($a['t']['rating'])<span class="flex items-center gap-0.5"><x-icon name="star" class="size-3 fill-amber-400 text-amber-400" />{{ $a['t']['rating'] }}</span>@endif
                <span class="truncate">{{ $a['t']['region'] }}</span>
                @if($a['t']['verified'])<x-icon name="badge-check" class="size-3.5 text-sky-400" />@endif
            </p>
        </div>
    </div>
    <p class="mt-2 text-xs text-muted" :class="open ? '' : 'line-clamp-2'" @click="open = !open">{{ $a['message'] }}</p>
    @if($a['video'])
        <div class="mt-2" x-show="open" x-cloak><x-video-player :video="$a['video']" light class="!rounded-xl" /></div>
        <button type="button" x-show="!open" @click="open = true" class="mt-2 text-xs flex items-center gap-1 text-fg text-start"><x-icon name="play" class="size-3.5" /> {{ __('Voir la vidéo de candidature') }}</button>
    @elseif($a['video_pending'])
        <p class="mt-2 text-[11px] text-muted flex items-center gap-1"><x-icon name="clock" class="size-3" /> {{ __('Vidéo en cours de vérification par l’agence') }}</p>
    @endif
    {{-- Déplacement sans glisser-déposer (mobile, clavier) --}}
    <div class="mt-3 flex flex-wrap gap-1">
        @foreach($labels as $s => $l)
            @continue($s === $a['status'])
            <button wire:click="move({{ $a['id'] }}, '{{ $s }}')" class="text-[11px] px-2 py-1 rounded-full bg-surface hover:bg-surface-strong">→ {{ $l }}</button>
        @endforeach
    </div>
</article>
