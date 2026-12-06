@php
    $flow = ['new' => 0, 'in_progress' => 1, 'selection_sent' => 2, 'done' => 3];
    $flowLabels = [__('Reçue'), __('L’agence s’en occupe'), __('Sélection / devis envoyé'), __('Terminée')];
@endphp
<div class="max-w-4xl space-y-4">
    <div class="card p-5 flex flex-wrap items-center justify-between gap-4">
        <p class="text-sm text-muted max-w-lg">{{ __('Chaque demande est traitée par :agency : disponibilités, devis et contrat. Vous êtes notifié(e) à chaque étape.', ['agency' => agency_name()]) }}</p>
        <a href="{{ route('company.assisted') }}" class="btn btn-secondary btn-sm"><x-icon name="sparkles" class="size-4" /> {{ __('Demande accompagnée') }}</a>
    </div>

    @forelse($requests as $r)
        <article class="card p-5" wire:key="req-{{ $r->id }}">
            <div class="flex flex-wrap items-start justify-between gap-3">
                <div>
                    <p class="text-xs text-muted">{{ __('request_type.'.$r->type) }} · {{ $r->created_at->translatedFormat('d M Y') }}</p>
                    <h3 class="font-semibold mt-1">
                        @if($r->talentProfile && $approved)<a href="{{ route('company.talent', $r->talentProfile) }}" wire:navigate class="hover:underline">{{ $r->talentProfile->publicName() }}</a>
                        @elseif($r->talentProfile){{ $r->talentProfile->publicName() }}
                        @else{{ \Illuminate\Support\Str::limit($r->message, 80) }}@endif
                    </h3>
                </div>
                <div class="flex items-center gap-2">
                    <span class="badge {{ $r->status === 'done' ? 'badge-success' : ($r->status === 'cancelled' ? 'badge-muted' : 'badge-pro') }}">{{ __('request_status.'.$r->status) }}</span>
                    @if($r->status === 'new')<button wire:click="cancel({{ $r->id }})" wire:confirm="{{ __('Annuler cette demande ?') }}" class="text-xs text-muted underline">{{ __('Annuler') }}</button>@endif
                </div>
            </div>
            @if($r->status !== 'cancelled')
                <ol class="mt-4 grid grid-cols-4 gap-1.5">
                    @foreach($flowLabels as $i => $l)
                        <li><span class="block h-1.5 rounded-full {{ ($flow[$r->status] ?? 0) >= $i ? 'bg-gradient-brand' : 'bg-surface-strong' }}"></span><span class="hidden sm:block text-[11px] mt-1.5 {{ ($flow[$r->status] ?? 0) >= $i ? 'text-fg' : 'text-muted' }}">{{ $l }}</span></li>
                    @endforeach
                </ol>
            @endif
            @if($r->proposals->count() && $approved)
                <div class="mt-4">
                    <p class="text-sm font-semibold mb-2">{{ __('Sélection proposée par l’agence') }}</p>
                    <div class="flex flex-wrap gap-2">
                        @foreach($r->proposals as $p)<a href="{{ route('company.talent', $p) }}" wire:navigate class="chip">{{ $p->publicName() }}@if($p->pivot->note)<span class="text-muted">· {{ \Illuminate\Support\Str::limit($p->pivot->note, 40) }}</span>@endif</a>@endforeach
                    </div>
                </div>
            @endif
        </article>
    @empty
        <div class="card p-10 text-center">
            <x-icon name="briefcase" class="size-10 mx-auto text-muted" />
            <p class="mt-3 font-semibold">{{ __('Aucune demande pour l’instant') }}</p>
            @if($approved)<a href="{{ route('company.explore') }}" wire:navigate class="btn btn-primary mt-5">{{ __('Explorer les talents') }}</a>@endif
        </div>
    @endforelse
    {{ $requests->links() }}
</div>
