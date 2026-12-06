{{-- Grille des vidéos d'un talent (dans son propre espace) avec statut de modération. --}}
@props(['videos'])
@if($videos->count())
    <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
        @foreach($videos as $v)
            <div class="card overflow-hidden" wire:key="v-{{ $v->uuid }}">
                <div class="relative">
                    @if($v->path)
                        <x-video-player :video="$v" class="rounded-none" />
                    @else
                        <div class="video-shell vertical rounded-none grid place-items-center"><span class="text-xs text-muted">{{ __('Traitement en cours…') }}</span></div>
                    @endif
                    <span class="absolute top-2 start-2 z-10 badge {{ ['approved' => 'badge-success', 'pending' => 'badge-warning', 'rejected' => 'badge-danger', 'processing' => 'badge-muted'][$v->status] }}">{{ __('video_status.'.$v->status) }}</span>
                    @if($v->kind === 'showreel')<span class="absolute top-2 end-2 z-10 badge badge-pro">{{ __('Showreel') }}</span>@endif
                </div>
                <div class="p-3 flex items-center justify-between gap-2">
                    <p class="text-xs truncate">{{ $v->title ?: ($v->format ? __('format.'.$v->format) : __('Sans titre')) }}</p>
                    <button type="button" wire:click="deleteVideo('{{ $v->uuid }}')" wire:confirm="{{ __('Supprimer cette vidéo ?') }}" class="text-muted hover:text-red-400 shrink-0" aria-label="{{ __('Supprimer') }}"><x-icon name="trash" class="size-4" /></button>
                </div>
                @if($v->status === 'rejected' && $v->rejection_reason)<p class="px-3 pb-3 text-xs text-red-400">{{ $v->rejection_reason }}</p>@endif
            </div>
        @endforeach
    </div>
@endif
