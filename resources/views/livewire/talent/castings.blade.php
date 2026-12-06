<div>
    @unless($published)
        <div class="card p-4 mb-6 text-sm !border-amber-400/30 flex items-center gap-3"><x-icon name="info" class="size-5 text-amber-300 shrink-0" /> {{ __('Vous pourrez postuler dès que votre profil sera publié par l’agence.') }}</div>
    @endunless
    <div class="flex rounded-full bg-surface p-1 text-sm w-fit mb-6">
        <button wire:click="$set('scope', 'match')" class="px-4 py-1.5 rounded-full {{ $scope === 'match' ? 'bg-surface-strong font-semibold' : 'text-muted' }}">{{ __('Pour moi') }}</button>
        <button wire:click="$set('scope', 'all')" class="px-4 py-1.5 rounded-full {{ $scope === 'all' ? 'bg-surface-strong font-semibold' : 'text-muted' }}">{{ __('Tous les castings') }}</button>
    </div>
    <div class="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        @forelse($rows as $r)
            @php $c = $r['casting']; @endphp
            <a href="{{ route('talent.castings.show', $c) }}" wire:navigate wire:key="tc-{{ $c->id }}" class="card card-hover p-5 flex flex-col">
                <div class="flex items-start justify-between gap-3">
                    <div class="flex flex-wrap gap-1.5">
                        @if($c->isSponsoredNow())<span class="badge badge-pro"><x-icon name="zap" class="size-3" /> {{ __('Sponsorisé') }}</span>@endif
                        @if(in_array($c->id, $applied))<span class="badge badge-success"><x-icon name="check" class="size-3" /> {{ __('Postulé') }}</span>@endif
                        @if($c->deadline && $c->deadline->diffInDays(now()) <= 3)<span class="badge badge-warning">{{ __('Bientôt clos') }}</span>@endif
                    </div>
                    <div class="ring-score shrink-0" style="--size:48px" x-data="ring({{ $r['score'] }})"><span class="text-[11px]">{{ $r['score'] }}%</span></div>
                </div>
                <h3 class="font-semibold mt-2 line-clamp-2">{{ $c->title }}</h3>
                <p class="text-xs text-muted mt-1">{{ $c->publisherLabel() }}</p>
                <p class="text-sm text-muted mt-3 line-clamp-3">{{ $c->description }}</p>
                <div class="mt-auto pt-4 flex flex-wrap gap-1.5 text-xs">
                    @if($c->category)<span class="badge badge-muted">{{ $c->category->t('name') }}</span>@endif
                    @if($c->niche)<span class="badge badge-muted">{{ $c->niche->t('name') }}</span>@endif
                    @if($c->budget_max)<span class="badge badge-muted">{{ $c->budget_min ? money($c->budget_min, $c->currency).' – ' : __('jusqu’à').' ' }}{{ money($c->budget_max, $c->currency) }}</span>@endif
                    @if($c->deadline)<span class="badge badge-muted"><x-icon name="clock" class="size-3" /> {{ $c->deadline->translatedFormat('d M') }}</span>@endif
                </div>
            </a>
        @empty
            <div class="col-span-full card p-10 text-center">
                <x-icon name="megaphone" class="size-10 mx-auto text-muted" />
                <p class="mt-3 font-semibold">{{ __('Aucun casting pour le moment') }}</p>
                <p class="text-sm text-muted mt-1">{{ __('Complétez votre profil (niches, langues, packs) pour recevoir les castings qui vous correspondent.') }}</p>
                @if($scope === 'match')<button wire:click="$set('scope', 'all')" class="btn btn-secondary mt-5">{{ __('Voir tous les castings') }}</button>@endif
            </div>
        @endforelse
    </div>
</div>
