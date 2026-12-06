<div class="grid lg:grid-cols-[1fr_1.3fr] gap-4 max-w-5xl">
    <form wire:submit="saveStatus" class="card p-6 space-y-4 h-fit">
        <h2 class="font-semibold">{{ __('Statut rapide') }}</h2>
        <div class="grid gap-2">
            @foreach(['available' => ['check-circle', __('Disponible')], 'busy' => ['ban', __('Occupé')], 'from' => ['calendar', __('Disponible à partir du…')]] as $val => [$icon, $lab])
                <label class="flex items-center gap-3 p-3 rounded-xl cursor-pointer {{ $status === $val ? 'bg-surface-strong ring-1 ring-[var(--u2)]' : 'bg-surface' }}">
                    <input type="radio" wire:model.live="status" value="{{ $val }}" class="sr-only"><x-icon :name="$icon" class="size-5" /> {{ $lab }}
                </label>
            @endforeach
        </div>
        @if($status === 'from')<input type="date" wire:model="from" class="field">@error('from')<p class="field-error">{{ $message }}</p>@enderror @endif
        <button class="btn btn-primary w-full">{{ __('Enregistrer') }}</button>
    </form>
    <div class="card p-6">
        <div class="flex items-center justify-between mb-4">
            <button wire:click="shift(-1)" class="btn btn-ghost btn-sm" aria-label="{{ __('Mois précédent') }}"><x-icon name="chevron-left" class="rtl:rotate-180" /></button>
            <h2 class="font-semibold capitalize">{{ $m->translatedFormat('F Y') }}</h2>
            <button wire:click="shift(1)" class="btn btn-ghost btn-sm" aria-label="{{ __('Mois suivant') }}"><x-icon name="chevron-right" class="rtl:rotate-180" /></button>
        </div>
        <div class="grid grid-cols-7 gap-1.5 text-center text-xs text-muted mb-2">
            @foreach(['L', 'M', 'M', 'J', 'V', 'S', 'D'] as $d)<span>{{ $d }}</span>@endforeach
        </div>
        <div class="grid grid-cols-7 gap-1.5">
            @for($i = 0; $i < $offset; $i++)<span></span>@endfor
            @for($day = 1; $day <= $m->daysInMonth; $day++)
                @php $date = $m->setDay($day); $iso = $date->toDateString(); $off = in_array($iso, $blocked); $past = $date->isBefore(today()); @endphp
                <button type="button" wire:click="toggleDay('{{ $iso }}')" @disabled($past)
                        class="aspect-square rounded-xl text-sm font-medium transition {{ $past ? 'opacity-30' : '' }} {{ $off ? 'bg-red-500/20 text-red-300 line-through' : 'bg-surface hover:bg-surface-strong' }} {{ $date->isToday() ? 'ring-1 ring-[var(--u2)]' : '' }}"
                        aria-pressed="{{ $off ? 'true' : 'false' }}">{{ $day }}</button>
            @endfor
        </div>
        <p class="text-xs text-muted mt-4">{{ __('Touchez un jour pour le marquer indisponible.') }}</p>
    </div>
</div>
