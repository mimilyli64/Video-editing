@php $badges = ['received' => 'badge-muted', 'shortlisted' => 'badge-warning', 'selected' => 'badge-success', 'rejected' => 'badge-danger']; @endphp
<div class="max-w-4xl space-y-3">
    @forelse($applications as $a)
        <div class="card p-4 sm:p-5 flex flex-wrap items-center gap-4" wire:key="ap-{{ $a->id }}">
            <div class="min-w-0 flex-1">
                <a href="{{ route('talent.castings.show', $a->casting) }}" wire:navigate class="font-semibold hover:underline line-clamp-1">{{ $a->casting->title }}</a>
                <p class="text-xs text-muted mt-1">{{ $a->casting->publisherLabel() }} · {{ __('Envoyée :when', ['when' => $a->created_at->diffForHumans()]) }}</p>
            </div>
            <span class="badge {{ $badges[$a->status] }}">{{ __('application.'.$a->status) }}</span>
            @if($a->status === 'received')<button wire:click="withdraw({{ $a->id }})" wire:confirm="{{ __('Retirer cette candidature ?') }}" class="text-xs text-muted underline">{{ __('Retirer') }}</button>@endif
        </div>
    @empty
        <div class="card p-10 text-center">
            <x-icon name="list" class="size-10 mx-auto text-muted" />
            <p class="mt-3 font-semibold">{{ __('Vous n’avez pas encore postulé') }}</p>
            <a href="{{ route('talent.castings') }}" wire:navigate class="btn btn-primary mt-5">{{ __('Voir les castings') }}</a>
        </div>
    @endforelse
</div>
