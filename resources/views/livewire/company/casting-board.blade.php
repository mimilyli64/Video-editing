@php
    $labels = ['received' => __('Reçues'), 'shortlisted' => __('Présélectionnées'), 'selected' => __('Retenues'), 'rejected' => __('Refusées')];
    $dots = ['received' => 'bg-sky-400', 'shortlisted' => 'bg-amber-400', 'selected' => 'bg-emerald-400', 'rejected' => 'bg-rose-400'];
@endphp
<div x-data="{ dragging: null, over: null }">
    <div class="flex flex-wrap items-center justify-between gap-3 mb-6">
        <div class="flex items-center gap-3">
            <a href="{{ route('company.castings') }}" wire:navigate class="text-sm text-muted hover:text-fg flex items-center gap-1"><x-icon name="arrow-left" class="size-4 rtl:rotate-180" /> {{ __('Castings') }}</a>
            <span class="badge {{ $casting->status === 'open' ? 'badge-success' : 'badge-muted' }}">{{ __('casting_status.'.$casting->status) }}</span>
            <span class="text-sm text-muted">{{ trans_choice(':n candidature|:n candidatures', $total, ['n' => $total]) }}</span>
        </div>
        <div class="flex rounded-full bg-surface p-1 text-sm">
            <button wire:click="$set('view', 'kanban')" class="px-3 py-1.5 rounded-full flex items-center gap-1.5 {{ $view === 'kanban' ? 'bg-surface-strong font-semibold' : 'text-muted' }}"><x-icon name="kanban" class="size-4" /> Kanban</button>
            <button wire:click="$set('view', 'list')" class="px-3 py-1.5 rounded-full flex items-center gap-1.5 {{ $view === 'list' ? 'bg-surface-strong font-semibold' : 'text-muted' }}"><x-icon name="list" class="size-4" /> {{ __('Liste') }}</button>
        </div>
    </div>

    @if($total === 0)
        <div class="card p-10 text-center">
            <x-icon name="clock" class="size-10 mx-auto text-muted" />
            <p class="mt-3 font-semibold">{{ __('Les candidatures arrivent') }}</p>
            <p class="text-sm text-muted mt-1">{{ __('Les talents correspondants sont prévenus. Vous recevrez une notification à chaque candidature.') }}</p>
        </div>
    @elseif($view === 'kanban')
        <div class="flex lg:grid lg:grid-cols-4 gap-4 overflow-x-auto snap-x pb-4 -mx-4 px-4 sm:mx-0 sm:px-0">
            @foreach($columns as $status => $items)
                <section class="snap-start shrink-0 w-[82%] sm:w-80 lg:w-auto rounded-2xl bg-surface/60 border border-line p-3 transition"
                         :class="over === '{{ $status }}' && 'ring-2 ring-[var(--u2)]/60'"
                         @dragover.prevent="over = '{{ $status }}'" @dragleave="over = null"
                         @drop.prevent="over = null; if (dragging) $wire.move(dragging, '{{ $status }}', {{ $items->count() }})">
                    <h3 class="flex items-center gap-2 px-1 pb-3 text-sm font-semibold"><span class="size-2 rounded-full {{ $dots[$status] }}"></span>{{ $labels[$status] }}<span class="ms-auto badge badge-muted">{{ $items->count() }}</span></h3>
                    <div class="space-y-3 min-h-24">
                        @foreach($items as $a)
                            @include('livewire.company.partials.application-card', ['a' => $a, 'labels' => $labels])
                        @endforeach
                    </div>
                </section>
            @endforeach
        </div>
    @else
        <div class="card divide-y divide-line">
            @foreach($columns->flatten(1)->sortByDesc('date') as $a)
                <div class="p-4 flex flex-wrap items-center gap-4" wire:key="row-{{ $a['id'] }}">
                    <a href="{{ route('company.talent', $a['t']['uuid']) }}" wire:navigate class="flex items-center gap-3 min-w-0 flex-1">
                        <span class="size-12 rounded-xl overflow-hidden bg-surface-strong shrink-0">@if($a['t']['cover'])<img src="{{ $a['t']['cover']['thumb'] }}" alt="" class="size-full object-cover">@endif</span>
                        <span class="min-w-0"><span class="block font-semibold text-sm truncate">{{ $a['t']['name'] }}</span><span class="block text-xs text-muted truncate">{{ $a['message'] }}</span></span>
                    </a>
                    <span class="text-xs text-muted">{{ $a['date']->diffForHumans() }}</span>
                    <select wire:change="move({{ $a['id'] }}, $event.target.value)" class="field !py-1.5 !w-auto text-sm">
                        @foreach($labels as $s => $l)<option value="{{ $s }}" @selected($a['status'] === $s)>{{ $l }}</option>@endforeach
                    </select>
                </div>
            @endforeach
        </div>
    @endif
</div>
