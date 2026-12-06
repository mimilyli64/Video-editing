<div class="lg:grid lg:grid-cols-[240px_1fr] gap-6">
    <aside class="mb-6 lg:mb-0">
        <div class="flex lg:flex-col gap-2 overflow-x-auto scrollbar-none pb-1">
            @foreach($lists as $l)
                <button wire:click="selectList({{ $l->id }})" class="shrink-0 flex items-center justify-between gap-3 rounded-xl px-3 py-2.5 text-sm text-start transition {{ $current?->id === $l->id ? 'bg-surface-strong text-fg font-semibold' : 'text-muted hover:bg-surface' }}">
                    <span class="truncate">{{ $l->name }}</span><span class="badge badge-muted">{{ $l->talents_count }}</span>
                </button>
            @endforeach
        </div>
        <form wire:submit="createList" class="mt-3 flex gap-2">
            <input wire:model="newName" class="field !py-2 text-sm" placeholder="{{ __('Nouvelle liste…') }}" maxlength="60">
            <button class="btn btn-secondary btn-sm shrink-0" aria-label="{{ __('Créer') }}"><x-icon name="plus" class="size-4" /></button>
        </form>
        @error('newName')<p class="field-error">{{ $message }}</p>@enderror
    </aside>

    <div>
        @if($current)
            <div class="flex flex-wrap items-center justify-between gap-3 mb-5">
                <form wire:submit="renameList" class="flex items-center gap-2" x-data="{ edit: false }">
                    <h2 x-show="!edit" class="font-display text-2xl font-bold">{{ $current->name }}</h2>
                    <button type="button" x-show="!edit" @click="edit = true; $nextTick(() => $refs.i.focus())" class="text-muted hover:text-fg" aria-label="{{ __('Renommer') }}"><x-icon name="edit" class="size-4" /></button>
                    <input x-show="edit" x-cloak x-ref="i" wire:model="rename" class="field !py-2" @keydown.escape="edit = false">
                    <button x-show="edit" x-cloak class="btn btn-secondary btn-sm">{{ __('OK') }}</button>
                </form>
                <div class="flex gap-2">
                    @if(count($talents))<button wire:click="addListToSquad" class="btn btn-secondary btn-sm"><x-icon name="users" class="size-4" /> {{ __('Tout ajouter à ma squad') }}</button>@endif
                    @if($lists->count() > 1)<button wire:click="deleteList" wire:confirm="{{ __('Supprimer cette liste ?') }}" class="btn btn-ghost btn-sm text-muted"><x-icon name="trash" class="size-4" /></button>@endif
                </div>
            </div>
            <div class="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-3 sm:gap-4">
                @forelse($talents as $t)
                    <div class="relative" wire:key="fav-{{ $t['uuid'] }}">
                        <x-talent-card :t="$t" favAction="" />
                        <div class="absolute top-3 end-3 z-20 flex gap-1" x-data="{ o: false }" @click.outside="o = false">
                            <button wire:click="remove('{{ $t['uuid'] }}')" class="size-9 rounded-full glass grid place-items-center" aria-label="{{ __('Retirer') }}"><x-icon name="heart" class="size-4 fill-[var(--u2)] text-[var(--u2)]" /></button>
                            @if($lists->count() > 1)
                                <button @click="o = !o" class="size-9 rounded-full glass grid place-items-center" aria-label="{{ __('Déplacer') }}"><x-icon name="layers" class="size-4" /></button>
                                <div x-show="o" x-cloak class="absolute end-0 top-11 w-48 glass rounded-xl p-1.5 text-sm">
                                    @foreach($lists->where('id', '!=', $current->id) as $l)<button wire:click="moveTo('{{ $t['uuid'] }}', {{ $l->id }})" class="block w-full text-start rounded-lg px-3 py-2 hover:bg-surface-strong truncate">→ {{ $l->name }}</button>@endforeach
                                </div>
                            @endif
                        </div>
                    </div>
                @empty
                    <div class="col-span-full card p-10 text-center">
                        <x-icon name="heart" class="size-10 mx-auto text-muted" />
                        <p class="mt-3 font-semibold">{{ __('Aucun talent dans cette liste') }}</p>
                        <p class="text-sm text-muted mt-1">{{ __('Cliquez sur le cœur d’un profil pour l’ajouter.') }}</p>
                        <a href="{{ route('company.explore') }}" wire:navigate class="btn btn-primary mt-5">{{ __('Explorer les talents') }}</a>
                    </div>
                @endforelse
            </div>
        @endif
    </div>
</div>
